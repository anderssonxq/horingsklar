"""One bounded official HTML fetch, never a crawler or an attachment downloader."""
from datetime import datetime,timezone
from html.parser import HTMLParser
import http.client
import ipaddress
import queue
import re
import socket
import ssl
import threading
import time
from urllib.parse import urlsplit,urljoin,unquote

from .admission import require
from .common import PROJECT_ROOT,Failure,read_json,sha,text_hash

POLICY=read_json(PROJECT_ROOT/'config/official-sources.json')


def validate_url(url):
    require(isinstance(url,str) and 0<len(url)<=2000 and not any(c.isspace() or ord(c)<32 for c in url),'unsupported_source_url')
    try:
        p=urlsplit(url)
        require(p.scheme=='https' and p.hostname in POLICY['hosts'] and p.netloc==p.hostname
                and not p.username and not p.password and not p.fragment
                and p.path.startswith(POLICY['path_prefix']) and p.path.endswith('.aspx')
                and not any(s in ('.','..') for s in unquote(p.path).split('/'))
                and '\\' not in unquote(url),'unsupported_source_url')
    except ValueError as exc:raise Failure('unsupported_source_url') from exc
    return p


def public_addresses(host):
    addresses=list(dict.fromkeys(info[4][0] for info in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)))
    require(bool(addresses) and all(ipaddress.ip_address(ip).is_global for ip in addresses),'source_private_destination')
    return addresses


def download(url,deadline,cancel,connections):
    """Resolve once per hop, validate all addresses, pin connection IP and TLS hostname."""
    for hop in range(POLICY['max_redirects']+1):
        p=validate_url(url);addresses=public_addresses(p.hostname)
        require(not cancel.is_set() and time.monotonic()<deadline,'source_fetch_timeout')
        connection=http.client.HTTPSConnection(p.hostname,timeout=max(.1,deadline-time.monotonic()),context=ssl.create_default_context())
        def connect(address,timeout=None,source_address=None,**kwargs):
            require(not cancel.is_set(),'source_fetch_timeout')
            sock=socket.create_connection((addresses[0],443),timeout=timeout)
            connections.append(sock)
            if cancel.is_set():sock.close();raise Failure('source_fetch_timeout')
            return sock
        connection._create_connection=connect
        connections.append(connection)
        try:
            connection.request('GET',p.path+('?' + p.query if p.query else ''),headers={
                'User-Agent':'Horingsklar/0.1 (local consultation preview)','Accept':'text/html','Accept-Encoding':'identity'})
            response=connection.getresponse()
            if response.status in (301,302,303,307,308):
                require(hop<POLICY['max_redirects'] and response.getheader('Location') is not None,'source_redirect_limit')
                url=urljoin(url,response.getheader('Location'));validate_url(url);continue
            require(response.status==200,'source_http_error')
            require(response.getheader('Content-Type','').split(';')[0].strip().lower()=='text/html','source_unsupported_type')
            require(response.getheader('Content-Encoding','identity').lower() in ('','identity'),'source_unsupported_type')
            length=response.getheader('Content-Length')
            require(length is None or length.isdigit() and int(length)<=POLICY['max_bytes'],'source_too_large')
            parts=[];size=0
            while True:
                require(not cancel.is_set() and time.monotonic()<deadline,'source_fetch_timeout')
                if connection.sock:connection.sock.settimeout(max(.1,deadline-time.monotonic()))
                chunk=response.read1(min(65536,POLICY['max_bytes']+1-size))
                if not chunk:break
                parts.append(chunk);size+=len(chunk);require(size<=POLICY['max_bytes'],'source_too_large')
            charset=response.headers.get_content_charset() or 'utf-8'
            require(charset.lower() in ('utf-8','utf8','iso-8859-1','windows-1252'),'source_unsupported_type')
            return b''.join(parts),url,charset
        finally:connection.close()
    raise Failure('source_redirect_limit')


class Element:
    def __init__(self,tag,attrs=()):self.tag=tag;self.attrs=dict(attrs);self.children=[]
    def text(self):return ''.join(c if isinstance(c,str) else c.text() for c in self.children)
    def nodes(self):
        yield self
        for child in self.children:
            if isinstance(child,Element):yield from child.nodes()


class Document(HTMLParser):
    VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(self):super().__init__(convert_charrefs=True);self.root=Element('root');self.stack=[self.root];self.count=0
    def handle_starttag(self,tag,attrs):
        self.count+=1;require(self.count<=50000 and len(self.stack)<=100,'source_too_large')
        node=Element(tag,attrs);self.stack[-1].children.append(node)
        if tag=='br':self.stack[-1].children.append('\n')
        if tag not in self.VOID:self.stack.append(node)
    def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs);self.handle_endtag(tag)
    def handle_endtag(self,tag):
        for index in range(len(self.stack)-1,0,-1):
            if self.stack[index].tag==tag:del self.stack[index:];break
    def handle_data(self,data):self.stack[-1].children.append(data)


def extract_article(raw,url,charset='utf-8'):
    require(len(raw)<=POLICY['max_bytes'],'source_too_large')
    try:html=raw.decode(charset,errors='strict')
    except (UnicodeError,LookupError) as exc:raise Failure('source_encoding_error') from exc
    doc=Document();doc.feed(html)
    articles=[n for n in doc.root.nodes() if n.tag=='article' and 'artikkel' in n.attrs.get('class','').split()]
    require(len(articles)==1,'source_article_not_found');article=articles[0]
    titles=[n for n in article.nodes() if n.tag=='h1'];require(len(titles)==1,'source_article_not_found')
    clean=lambda value:re.sub(r'\s+',' ',value.replace('\xa0',' ')).strip()
    title=clean(titles[0].text());require(0<len(title)<=300,'source_article_not_found')
    blocks=[];attachments=[];removed={'excluded_blocks':0,'email_addresses':0}
    def excluded(node):
        classes=(node.attrs.get('class','')+' '+node.attrs.get('id','')).lower()
        return node.tag in ('script','style','nav','footer','figure','figcaption','form','aside') or any(k in classes for k in ('byline','kontakt','contact','credit','caption','image','bilde'))
    def visible(node):
        if isinstance(node,str):return node
        if excluded(node):return ''
        return ''.join(visible(c) for c in node.children)
    def walk(node):
        if isinstance(node,str):return
        if excluded(node):
            removed['excluded_blocks']+=1;return
        if node.tag=='a':
            href=urljoin(url,node.attrs.get('href',''))
            if urlsplit(href).scheme=='https' and re.search(r'\.pdf(?:[?#]|$)',href,re.I):attachments.append(href)
        if node.tag in ('h1','h2','h3','p','li','td','th','blockquote') and not any(isinstance(c,Element) and c.tag in ('p','ul','ol','div') for c in node.children):
            text=clean(visible(node))
            if text:
                text,count=re.subn(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}','[e-postadresse utelatt – se kilden]',text)
                removed['email_addresses']+=count
                blocks.append(text)
            # Links are metadata only. Never follow them.
            for child in node.children:
                if isinstance(child,Element) and child.tag=='a':walk(child)
            return
        for child in node.children:walk(child)
    walk(article)
    text='\n\n'.join(blocks)
    require(0<len(text)<=POLICY['max_text_chars'],'source_text_too_long')
    return {'title':title,'text':text,'attachments':list(dict.fromkeys(attachments)),
            'preprocessing':removed,'extraction_version':'innlandet-article-1'}


def fetch_notice(url):
    validate_url(url);result=queue.Queue(maxsize=1);cancel=threading.Event();connections=[]
    deadline=time.monotonic()+POLICY['timeout_seconds']
    def worker():
        try:result.put((True,download(url,deadline,cancel,connections)))
        except (OSError,ValueError,http.client.HTTPException,Failure) as exc:result.put((False,exc))
    thread=threading.Thread(target=worker,daemon=True);thread.start()
    try:
        try:ok,value=result.get(timeout=POLICY['timeout_seconds'])
        except queue.Empty as exc:raise Failure('source_fetch_timeout') from exc
        if not ok:
            if isinstance(value,Failure):raise value
            raise Failure('source_fetch_failed') from value
        raw,actual_url,charset=value
        article=extract_article(raw,actual_url,charset)
        return {**article,'requested_url':url,'source_url':actual_url,'publisher':POLICY['publisher'],
                'retrieved_at':datetime.now(timezone.utc).isoformat(),'html_sha256':sha(raw),
                'extracted_sha256':text_hash(article['text']),'policy_version':POLICY['policy_version'],
                'attachments_analyzed':False}
    finally:
        cancel.set()
        for connection in connections:
            try:
                if isinstance(connection,socket.socket):connection.shutdown(socket.SHUT_RDWR)
                connection.close()
            except OSError:pass
