"""Curated, read-only loopback viewer. No ProductService, model or fetch actions."""
import argparse
from datetime import datetime
import hashlib
import html
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import re
import socket
from urllib.parse import urlsplit
from .common import PROJECT_ROOT,Failure,canonical
from .admission import admit,privacy_backstop,require,validate_source
from .pdf_document import verify_quote
from .presentation import html_card,markdown_card,source_ids
from .presentation_time import display_clock
from .calendar_export import export_calendar

LABEL='Lagret demonstrasjonsresultat – ikke ny analyse.'
MAX_JSON=4_000_000


def digest(raw):return hashlib.sha256(raw).hexdigest()
def esc(value):return html.escape(str(value),quote=True)


class SavedExamples:
    def __init__(self,root=PROJECT_ROOT,catalog=None):
        self.root=Path(root).resolve()
        rows=catalog if catalog is not None else json.loads((self.root/'config/demo-examples.json').read_bytes())['examples']
        self.examples={row['id']:row for row in rows}
        require(len(self.examples)==len(rows) and all(re.fullmatch(r'[a-z][a-z0-9-]*',k) for k in self.examples),'demo_catalog')

    def file(self,relative,maximum=MAX_JSON):
        path=self.root/relative
        require(not Path(relative).is_absolute() and path.resolve().is_relative_to(self.root),'demo_path')
        for p in (path,*path.parents):
            if p==self.root:break
            require(not p.is_symlink() and not getattr(p,'is_junction',lambda:False)(),'demo_path')
        require(path.is_file() and path.stat().st_size<=maximum,'demo_missing_or_large')
        return path.read_bytes()

    def read(self,relative,expected=None):
        raw=self.file(relative)
        require(expected is None or digest(raw)==expected,'demo_hash_mismatch')
        return json.loads(raw)

    def load(self,ident):
        require(ident in self.examples,'demo_not_found');spec=self.examples[ident]
        require(re.fullmatch(r'\d{8}T\d{12}Z-[a-f0-9]{8}',spec['run']),'demo_catalog')
        folder=('runs/product/' if spec['kind']=='notice' else 'runs/pdf-questions/')+spec['run']
        meta=self.read(folder+'/metadata.json')
        require(meta['status']=='saved','demo_not_saved')
        clock=datetime.fromisoformat(meta.get('started_at',meta.get('reference_clock')))
        require(clock.tzinfo is not None,'demo_clock')
        raw_result=self.read(folder+'/result.json',spec['result_sha256'])
        value={'spec':spec,'metadata':meta,'clock':clock,'folder':folder,'result':raw_result}
        if spec['kind']=='notice':return self.notice(value)
        require(spec['kind']=='pdf','demo_catalog')
        return self.pdf(value)

    def pdf(self,value):
        spec=value['spec'];folder=value['folder'];original=value['result']
        expected=spec['document_sha256']
        require(re.fullmatch('[a-f0-9]{64}',expected) is not None and original['document_sha256']==expected,'demo_document_hash')
        document_id='pdf_'+expected[:32]
        require(original['document_id']==document_id,'demo_document_hash')
        # Ignore all historical absolute C: paths and similar filenames. Select
        # the retained source record by its pinned JSON digest AND PDF-byte hash.
        directory=self.root/'runs/pdf-documents'/document_id
        require(directory.resolve().is_relative_to(self.root) and directory.is_dir(),'demo_document_missing')
        document=None;document_relative=None
        for p in sorted(directory.glob('*/document.json')):
            relative=p.relative_to(self.root).as_posix();raw=self.file(relative)
            if digest(raw)!=spec['document_record_sha256']:continue
            document=json.loads(raw);document_relative=p.with_name('document.pdf').relative_to(self.root).as_posix();break
        require(document is not None,'demo_document_missing')
        pdf=self.file(document_relative,8_000_000)
        require(digest(pdf)==expected and document['sha256']==expected and document['id']==document_id,'demo_document_hash')
        review=document['review'];human=review.get('human_review')
        require(review['kind']=='original_project_synthetic' or review['kind']=='reviewed_local_file' and
                isinstance(human,dict) and human.get('actor')=='user' and human.get('scope')=='selected_file_privacy_rights_and_coverage' and
                human.get('document_sha256')==expected and bool(human.get('confirmed_at')),'demo_review_missing')
        question=self.read(folder+'/question.json')
        require(question['document_sha256']==expected and question['question']==original['question'],'demo_question_binding')
        retrieval=self.read(folder+'/retrieval.json')['passages'];rows={r['id']:r for r in retrieval}
        require(len(rows)==len(retrieval),'demo_citation_binding')
        for row in retrieval:verify_quote(document,row)
        payload=self.read(folder+'/pdf_answer/payload.bin')
        raw_response=self.read(folder+'/pdf_answer/raw-response.bin')
        require(json.loads(raw_response['content'])==payload and payload['points']==original.get('original_points',original['points']),'demo_response_binding')
        sent=json.loads(self.read(folder+'/pdf_answer/messages.json')[1]['content'])
        require(sent['question']==original['question'],'demo_question_binding')
        for row in sent['passages']:
            require(row['id'] in rows and row['pdf_page']==rows[row['id']]['page'] and row['text']==rows[row['id']]['quote'],'demo_prompt_binding')
        sent_ids={r['id'] for r in sent['passages']}
        result=original
        if spec.get('offline_replay'):
            result=self.read(spec['offline_replay'],spec['replay_sha256'])
            require(result['document_sha256']==expected and result['question']==original['question'] and
                    result['original_points']==payload['points'],'demo_response_binding')
        citations={c['id']:c for c in result['citations']}
        require(len(citations)==len(result['citations']),'demo_citation_binding')
        for c in citations.values():
            require(c['id'] in sent_ids and c==verify_quote(document,rows[c['id']]),'demo_citation_binding')
        for point in result['points']:
            privacy_backstop(point['text'])
            require(bool(point['evidence']) and all(i in citations for i in point['evidence']),'demo_citation_binding')
        value.update(result=result,document=document,pdf=pdf,citations=citations)
        return value

    def notice(self,value):
        folder=value['folder'];clock=value['clock'];result=value['result']
        manifest=self.read(folder+'/manifest.json')
        for name in ('packet.json','ledger.json','result.json','metadata.json'):
            require(digest(self.file(folder+'/'+name))==manifest[name],'demo_hash_mismatch')
        packet=self.read(folder+'/packet.json');book=self.read(folder+'/ledger.json')
        require(len(packet['sources'])==1,'demo_source_binding');source=packet['sources'][0]
        source_hash=validate_source(source,clock)
        privacy_backstop({'sources':[source],'packet_id':packet['packet_id']},generated_packet_id='notice_'+source_hash[:16])
        if packet['input_kind']=='OFFICIAL_URL':
            from .official_source import validate_url
            validate_url(source['url'])  # syntax/policy only; never performs IO
            prov=packet['provenance'];confirmation=prov['privacy_confirmation']
            require(prov['preview_sha256']==source_hash and confirmation['preview_sha256']==source_hash and
                confirmation['actor'] in ('user','agent_development') and confirmation['scope']=='exact_preview_no_identifying_personal_data' and
                bool(confirmation['confirmed_at']) and prov['source_url']==source['url'],'demo_review_missing')
        else:admit(packet,clock)
        require(result['binding']['packet_sha256']==digest(canonical(packet)) and result['binding']==book['binding'],'demo_source_binding')
        require(result['binding']['source_sha256'][source['source_id']]==source_hash,'demo_source_binding')
        candidates={c['id']:c for c in book['candidates']}
        for c in candidates.values():
            require(c['source_sha256']==source_hash and source['text'][c['start']:c['end']]==c['quote'] and
                source['text'][c['context_start']:c['context_end']]==c['context'],'demo_citation_binding')
        require(source_ids(result)<=candidates.keys(),'demo_citation_binding')
        value.update(packet=packet,book=book)
        return value


def safe_metadata(value):
    return {k:value['metadata'][k] for k in ('started_at','reference_clock','elapsed_seconds','method','origin','model_calls') if k in value['metadata']}


def page(title,body):
    return ('<!doctype html><html lang="nb"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>'+esc(title)+' · Høringsklar</title><link rel="stylesheet" href="/style.css"><script src="/saved.js" defer></script>'
        '<header><strong>Høringsklar</strong><p>Lagrede demonstrasjonsresultater</p></header><main><nav><a href="/">Alle lagrede eksempler</a></nav>'+body+'</main></html>').encode()


def render(value):
    spec=value['spec'];ident=spec['id'];result=value['result'];stamp=display_clock(value['clock']).isoformat()
    prefix='<section class="saved-banner"><h1>'+esc(spec['title'])+'</h1><p><strong>'+LABEL+'</strong></p><p>'+esc(spec['note'])+'</p>'
    prefix+='<p>Registrert analysetid: <time>'+esc(stamp)+'</time> · '+esc(value['metadata']['elapsed_seconds'])+' sekunder · kjøring '+esc(spec['run'])+'</p>'
    if spec.get('offline_replay'):prefix+='<p><strong>Lagret frakoblet kodegjenspilling av den opprinnelige modellresponsen. Ingen ny modellkjøring.</strong></p>'
    prefix+='<p><a href="/example/'+ident+'/json" download>Last ned JSON</a> · <a href="/example/'+ident+'/markdown" download>Last ned Markdown</a></p></section>'
    if spec['kind']=='notice':
        prefix+='<p class="historical-clock"><strong>Historisk visningsklokke: '+esc(stamp)+'. Relative dager gjelder denne registrerte tiden, ikke i dag.</strong></p>'
        card=html_card(value['packet'],value['book'],result,value['metadata']['method'],value['metadata']['elapsed_seconds'],value['clock'],safe_metadata(value))
        return page(spec['title'],prefix+card)
    doc=value['document'];url='/example/'+ident+'/source.pdf'
    body='<article class="review-card"><h2>Spørsmål til valgt PDF</h2><p>'+esc(result['question'])+'</p>'
    body+='<p>Kilde: '+esc(doc['filename'])+' · '+str(len(doc['pages']))+' fysiske PDF-sider. Bare dette dokumentet gjelder.</p><p class="hash">SHA-256: '+esc(doc['sha256'])+'</p>'
    body+='<p><a href="'+url+'#page=1" target="_blank" rel="noopener">Åpne den eksakte kilde-PDF-en</a></p>'
    if doc['review'].get('human_review'):body+='<details><summary>Lagret dokumentdekning</summary><p>'+esc(doc['review']['human_review']['coverage'])+'</p></details>'
    body+='<p>Utkast. Sidebelegg bekrefter kilden; de beviser ikke at modellens tolkning er riktig.</p><h2>Lagret svar</h2>'
    if result['insufficient_support']:body+='<p>'+esc(result['message'])+'</p>'
    for point in result['points']:
        body+='<p>'+esc(point['text'])+' '+''.join('<a class="source-link" data-source="'+esc(i)+'" href="#'+esc(i)+'" aria-label="Vis støttesitat fra PDF-side '+str(value['citations'][i]['page'])+'">[PDF-side '+str(value['citations'][i]['page'])+']</a>' for i in point['evidence'])+'</p>'
    body+='<h2>Støttende kildeutdrag</h2>'
    for c in result['citations']:
        body+='<section class="quote" id="'+esc(c['id'])+'" tabindex="-1"><h3>PDF-side '+str(c['page'])+'</h3>'
        if c.get('original_page'):body+='<p>Opprinnelig fysisk PDF-side: '+str(c['original_page'])+'</p>'
        body+='<p><a href="'+url+'#page='+str(c['page'])+'" target="_blank" rel="noopener">Åpne PDF-side '+str(c['page'])+'</a></p><blockquote>'+esc(c['quote'])+'</blockquote>'
        body+='<details><summary>Tekniske kildeopplysninger</summary><p>Lagret PDF-sidemerke: '+esc(c['printed_label'])+' (kan avvike fra det trykte sidetallet i selve siden).</p><p>'+esc(c['id'])+' · tegn '+str(c['start'])+'–'+str(c['end'])+'</p></details></section>'
    return page(spec['title'],prefix+body+'</article>')


def markdown(value):
    spec=value['spec'];result=value['result'];ident=spec['id']
    out=LABEL+'\n\n'+spec['title']+'\n\n'+spec['note']+'\n\nRegistrert analysetid: '+display_clock(value['clock']).isoformat()+'\n\n'
    if spec['kind']=='notice':
        return out+'Historisk visningsklokke; relative dager gjelder analysetiden, ikke i dag.\n\n'+markdown_card(value['packet'],value['book'],result,safe_metadata(value),value['clock'])
    if spec.get('offline_replay'):out+='Lagret frakoblet kodegjenspilling, ikke ny modellkjøring.\n\n'
    out+='Spørsmål: '+esc(result['question'])+'\n\nDokument SHA-256: '+value['document']['sha256']+'\n\n'
    out+='Kilde-PDF: source.pdf (last ned separat fra samme lagrede eksempel; SHA-256 ovenfor må stemme).\n\n'
    for point in result['points']:out+=esc(point['text'])+' '+', '.join('[PDF-side '+str(value['citations'][i]['page'])+'](#'+i+')' for i in point['evidence'])+'\n\n'
    if result['insufficient_support']:out+=esc(result['message'])+'\n\n'
    for c in result['citations']:
        out+='<a id="'+c['id']+'"></a>\n\nPDF-side '+str(c['page'])+' · opprinnelig fysisk PDF-side '+str(c.get('original_page') or 'ukjent')+'\n\n'
        out+='\n'.join('> '+esc(line) for line in c['quote'].splitlines())+'\n\n'
    return out


SCRIPT=b"document.addEventListener('click',e=>{const a=e.target.closest('[data-source]');if(a){const q=document.getElementById(a.dataset.source);if(q){e.preventDefault();for(let p=q;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;q.focus();q.scrollIntoView({block:'start'});}}const b=e.target.closest('[data-calendar]');if(b)location.href=location.pathname+'/calendar/'+encodeURIComponent(b.dataset.calendar);});"
STYLE=b"body{font:18px/1.6 system-ui,sans-serif;background:#f4f7f5;color:#18362f;margin:0}header,main{max-width:1050px;margin:auto;padding:24px}header{border-bottom:2px solid #376c58}a{color:#14543f;text-underline-offset:.2em}a:focus-visible,summary:focus-visible,button:focus-visible{outline:3px solid #8b4b00;outline-offset:3px}.review-card,.saved-banner{background:white;padding:24px;margin:24px 0;border:1px solid #b6c8c0;border-radius:12px}.saved-banner{border-left:6px solid #8b4b00}.quote{border-left:4px solid #376c58;padding:12px 20px;margin:24px 0}.quote:focus{outline:3px solid #8b4b00}blockquote,pre{white-space:pre-wrap;overflow-wrap:anywhere;margin-left:0}.hash{overflow-wrap:anywhere}.source-link{display:inline-block;padding:8px}.date-priority{display:flex;gap:24px}.date-priority>section{flex:1}.date-value{font-size:1.5rem;font-weight:bold}summary{cursor:pointer;padding:12px 0}button{font:inherit;padding:12px}li{margin:12px 0}.unavailable{color:#8b2727}@media(max-width:600px){main,header{padding:12px}.review-card,.saved-banner{padding:16px}.date-priority{display:block}}"


def handler(examples):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def send(self,status,body,kind='text/html; charset=utf-8',filename=None):
            self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
            if filename:self.send_header('Content-Disposition','attachment; filename="'+filename+'"')
            self.end_headers();self.wfile.write(body)
        def do_POST(self):self.send(405,b'Read only','text/plain')
        do_PUT=do_POST;do_DELETE=do_POST;do_PATCH=do_POST
        def do_GET(self):
            if self.headers.get('Host') not in ('127.0.0.1:'+str(self.server.server_port),'localhost:'+str(self.server.server_port)):
                return self.send(403,b'Loopback only','text/plain')
            path=urlsplit(self.path).path
            try:
                if path=='/health':return self.send(200,b'{"app":"Horingsklar saved demo","status":"ok","read_only":true}','application/json')
                if path=='/style.css':return self.send(200,STYLE,'text/css')
                if path=='/saved.js':return self.send(200,SCRIPT,'text/javascript')
                if path=='/':
                    body='<h1>Lagrede demonstrasjonsresultater</h1><p>'+LABEL+'</p><p>Visning bruker ingen modellforespørsler eller automatisk kildehenting. Liveflyten ligger i den vanlige appen.</p><ul>'
                    for ident,spec in examples.examples.items():
                        try:examples.load(ident);body+='<li><a href="/example/'+ident+'">'+esc(spec['title'])+'</a></li>'
                        except (Failure,OSError,ValueError,KeyError,TypeError):body+='<li class="unavailable">'+esc(spec['title'])+' – lokale filer mangler eller kan ikke verifiseres.</li>'
                    return self.send(200,page('Lagrede eksempler',body+'</ul>'))
                parts=path.split('/')
                require(len(parts)>=3 and parts[1]=='example' and parts[2] in examples.examples,'demo_not_found')
                value=examples.load(parts[2]);tail=parts[3:]
                if not tail:return self.send(200,render(value))
                if tail==['source.pdf'] and value['spec']['kind']=='pdf':return self.send(200,value['pdf'],'application/pdf')
                if tail==['json']:
                    data={'label':LABEL,'run_id':value['spec']['run'],'metadata':safe_metadata(value),'result':value['result']}
                    if value['spec']['kind']=='notice':data.update(packet=value['packet'],ledger=value['book'])
                    else:data['document_sha256']=value['document']['sha256']
                    return self.send(200,json.dumps(data,ensure_ascii=False,indent=2).encode(),'application/json','lagret-resultat.json')
                if tail==['markdown']:return self.send(200,markdown(value).encode(),'text/markdown; charset=utf-8','lagret-resultat.md')
                if len(tail)==2 and tail[0]=='calendar' and value['spec']['kind']=='notice':
                    return self.send(200,export_calendar(value['packet'],value['result'],tail[1]),'text/calendar','lagret-dato.ics')
                raise Failure('demo_not_found')
            except (Failure,OSError,ValueError,KeyError,TypeError):
                self.send(404,page('Ikke tilgjengelig','<h1>Eksemplet kan ikke vises</h1><p>Lokale filer mangler eller kildebindingen kunne ikke verifiseres. Ingen ny analyse eller kildehenting er startet.</p>'))
    return Handler


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--port',type=int,default=59003);args=parser.parse_args()
    class Server(ThreadingHTTPServer):
        allow_reuse_address=False
        def server_bind(self):
            if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
            super().server_bind()
    server=Server(('127.0.0.1',args.port),handler(SavedExamples()))
    print('Høringsklar lagrede eksempler: http://127.0.0.1:'+str(server.server_port),flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()


if __name__=='__main__':main()
