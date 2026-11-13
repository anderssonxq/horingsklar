"""Local presentation app. Start: python -m horingsklar.product_web"""
import argparse
import copy
import json
import secrets
import socket
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import uuid

from .common import PROJECT_ROOT,Failure,canonical,no_duplicates
from .product import ProductService,RequestStop,user_error
from .product_render import markdown_card
from .official_source import fetch_notice


class LocalServer(ThreadingHTTPServer):
    # Windows SO_REUSEADDR permits two live listeners on one port. This app
    # must reject a second launch rather than route a notice to an old instance.
    allow_reuse_address=False
    def server_bind(self):
        if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()


class Application:
    def __init__(self,service=None,development=False,fetcher=None):
        self.service=service or ProductService(development=development)
        self.token=secrets.token_hex(32);self.jobs={};self.actions={};self.lock=threading.Lock();self.active=None
        # Drafts live only in this process. The browser stores an opaque key/revision.
        self.sessions={};self.instance=uuid.uuid4().hex
        self.previews={};self.fetcher=fetcher or fetch_notice

    def session(self,ident):
        if not ident or len(ident)>80 or not all(c.isalnum() or c=='-' for c in ident):raise Failure('invalid_form')
        return self.sessions.setdefault(ident,{'revision':0,'form':None,'example':'','job_id':None,'fetch':None})

    def fetch(self,body,session_id):
        revision=body.get('revision');url=body.get('url')
        if type(revision) is not int or revision<1:raise Failure('invalid_form')
        from .official_source import validate_url
        validate_url(url)
        from .admission import privacy_backstop
        privacy_backstop(url)
        RequestStop(root=self.service.root).check()
        with self.lock:
            session=self.session(session_id)
            if revision<=session['revision']:raise Failure('stale_draft')
            if self.active and self.jobs[self.active]['status']=='running':raise Failure('product_busy')
            session.update(revision=revision,form={'input_route':'url','fetch_url':url},job_id=None,
                           fetch={'status':'running','message':'Henter og avgrenser kunngjøringssiden …'})
        def work():
            try:
                record=self.fetcher(url);RequestStop(root=self.service.root).check();ident=uuid.uuid4().hex
                with self.lock:
                    if session['revision']!=revision:return
                    self.previews[ident]={'session':session_id,'record':record}
                    session.update(form={'input_route':'url','kind':'OFFICIAL_URL','preview_id':ident,
                        'fetch_url':url,'title':record['title'],'text':record['text'],'url':record['source_url'],
                        'publisher':record['publisher'],'mode':'model','privacy_confirm':False,'confirmed_revision':None,
                        'source_details':{k:record[k] for k in ('source_url','publisher','retrieved_at','preprocessing','attachments_analyzed')}},
                        fetch={'status':'saved','message':'Kunngjøringen er hentet. Se over teksten før analyse.'})
            except (Failure,OSError,ValueError,KeyError) as exc:
                code=str(exc) if isinstance(exc,Failure) else 'source_fetch_failed'
                with self.lock:
                    if session['revision']==revision:session['fetch']={'status':'failed','message':user_error(code),'code':code}
        threading.Thread(target=work,daemon=True).start()
        return self.recover(session_id)

    def draft(self,ident,body):
        revision=body.get('revision');form=body.get('form');example=body.get('example','')
        if type(revision) is not int or revision<1 or not isinstance(form,dict) or not isinstance(example,str) or len(example)>80:
            raise Failure('invalid_form')
        with self.lock:
            session=self.session(ident)
            if revision>session['revision']:
                session.update(revision=revision,form=copy.deepcopy(form),example=example,job_id=None,fetch=None)
            return copy.deepcopy(session)

    def recover(self,ident):
        with self.lock:
            session=copy.deepcopy(self.session(ident))
            job=self.jobs.get(session['job_id'])
            return {**session,'instance':self.instance,'job':self.public(job) if job else None}

    def begin(self,body,session_id=None):
        action=body.get('action_id');form=body.get('form')
        if not isinstance(action,str) or len(action)>80 or not isinstance(form,dict):raise Failure('invalid_form')
        with self.lock:
            key=(session_id,action)
            if key in self.actions:
                job=self.jobs[self.actions[key]]
                if job['form']!=form:raise Failure('action_input_changed')
                return job
            session=self.session(session_id) if session_id else None
            if session is not None:
                revision=body.get('revision')
                if type(revision) is not int or revision<session['revision']:raise Failure('stale_draft')
            if self.active and self.jobs[self.active]['status']=='running':raise Failure('product_busy')
            record=None
            if form.get('kind')=='OFFICIAL_URL':
                preview=self.previews.get(form.get('preview_id'))
                if not preview or preview['session']!=session_id:raise Failure('url_preview_unavailable')
                if form.get('privacy_confirm') is not True:raise Failure('preview_privacy_confirmation_required')
                if form.get('confirmed_revision')!=revision:raise Failure('preview_confirmation_stale')
                if session['revision']==revision and session['form']!=form:raise Failure('stale_draft')
                record=copy.deepcopy(preview['record'])
            ident=uuid.uuid4().hex;event=threading.Event()
            job={'id':ident,'status':'running','message':'Klargjør analysen …','started':time.monotonic(),
                 'event':event,'answer':None,'form':copy.deepcopy(form)}
            self.jobs[ident]=job;self.actions[key]=ident;self.active=ident
            if session is not None:
                session.update(revision=revision,form=copy.deepcopy(form),example=body.get('example',''),job_id=ident)
        def work():
            try:
                analysis_form=copy.deepcopy(form)
                if record is not None:analysis_form['draft_revision']=revision
                options={'source_record':record} if record is not None else {}
                answer=self.service.analyse(analysis_form,stop=RequestStop(event,self.service.root),progress=lambda text:job.update(message=text),**options)
                job.update(answer=answer,status=answer['metadata']['status'])
            except Exception:
                job.update(status='failed',message='Kortet kunne ikke lagres. Ingen lagret suksess er rapportert.')
        threading.Thread(target=work,daemon=True).start()
        return job

    def public(self,job):
        answer=job['answer'];meta=answer['metadata'] if answer else None
        return {'id':job['id'],'status':job['status'],'message':job['message'],
            'elapsed':round(time.monotonic()-job['started'],1) if not meta else meta['elapsed_seconds'],
            'card_html':answer['card_html'] if answer and job['status']=='saved' else None,
            'metadata':meta,'result':answer['result'] if answer else None}


def make_handler(app):
    class Handler(BaseHTTPRequestHandler):
        server_version='HoringsklarLocal/1'
        def log_message(self,*args):pass  # No raw notice text, URLs or tokens in access logs.
        def send(self,status,content,kind='application/json; charset=utf-8'):
            raw=canonical(content) if isinstance(content,(dict,list)) else content
            self.send_response(status);self.send_header('Content-Type',kind)
            self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
            self.end_headers();self.wfile.write(raw)
        def safe_host(self):
            return self.headers.get('Host') in ('127.0.0.1:'+str(self.server.server_port),'localhost:'+str(self.server.server_port))
        def authenticated(self):return self.safe_host() and secrets.compare_digest(self.headers.get('X-Horingsklar-Token',''),app.token)
        def do_GET(self):
            if not self.safe_host():return self.send(403,{'error':'Ugyldig lokal adresse.'})
            path=urlsplit(self.path).path
            if path=='/':
                raw=(PROJECT_ROOT/'web/index.html').read_text(encoding='utf-8').replace('__APP_TOKEN__',app.token)
                return self.send(200,raw.encode(),'text/html; charset=utf-8')
            if path=='/health':return self.send(200,{'status':'ok','app':'Høringsklar'})
            if path=='/app.js':return self.send(200,(PROJECT_ROOT/'web/app.js').read_bytes(),'text/javascript; charset=utf-8')
            if not self.authenticated():return self.send(403,{'error':'Åpne appen på den lokale startadressen.'})
            if path=='/api/session':
                try:return self.send(200,app.recover(self.headers.get('X-Horingsklar-Session')))
                except Failure:return self.send(400,{'error':'Ugyldig nettleserøkt.'})
            if path=='/api/examples':return self.send(200,json.loads((PROJECT_ROOT/'examples/notices.json').read_bytes()))
            if path=='/api/model':return self.send(200,{'name':app.service.model.name,**app.service.model.status(),
                'development':app.service.development,'development_requests':app.service.allowance.used() if app.service.development else None})
            parts=path.split('/')
            if len(parts)>=4 and parts[1:3]==['api','jobs'] and parts[3] in app.jobs:
                job=app.jobs[parts[3]]
                if len(parts)==4:return self.send(200,app.public(job))
                if len(parts)==5 and job['status']=='saved':
                    folder=Path(job['answer']['directory'])
                    if parts[4]=='markdown':
                        # Render a new standalone export; never overwrite saved historical cards.
                        data={name:json.loads((folder/(name+'.json')).read_bytes()) for name in ('packet','ledger','result','metadata')}
                        return self.send(200,markdown_card(data['packet'],data['ledger'],data['result'],data['metadata']).encode('utf-8'),'text/markdown; charset=utf-8')
                    if parts[4]=='json':
                        names=('packet','ledger','decision','result','metadata')
                        return self.send(200,{k:json.loads((folder/(k+'.json')).read_bytes()) for k in names})
            return self.send(404,{'error':'Fant ikke det lagrede kortet.'})
        def do_POST(self):
            if not self.authenticated():return self.send(403,{'error':'Ugyldig lokal forespørsel.'})
            origin=self.headers.get('Origin')
            if origin and origin not in ('http://127.0.0.1:'+str(self.server.server_port),'http://localhost:'+str(self.server.server_port)):
                return self.send(403,{'error':'Ugyldig opprinnelse.'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=65536:raise Failure('input_too_large')
                body=json.loads(self.rfile.read(length).decode('utf-8'),object_pairs_hook=no_duplicates)
                path=urlsplit(self.path).path
                if path=='/api/session':return self.send(200,app.draft(self.headers.get('X-Horingsklar-Session'),body))
                if path=='/api/fetch':return self.send(202,app.fetch(body,self.headers.get('X-Horingsklar-Session')))
                if path=='/api/analyse':return self.send(202,app.public(app.begin(body,self.headers.get('X-Horingsklar-Session'))))
                if path=='/api/shutdown':
                    for job in list(app.jobs.values()):job['event'].set()
                    threading.Thread(target=self.server.shutdown,daemon=True).start()
                    return self.send(200,{'shutdown_requested':True})
                if path.startswith('/api/cancel/'):
                    ident=path.rsplit('/',1)[-1]
                    if ident in app.jobs:app.jobs[ident]['event'].set();return self.send(200,{'cancel_requested':True})
                return self.send(404,{'error':'Ukjent handling.'})
            except (Failure,ValueError,TypeError,KeyError) as exc:
                code=str(exc) if isinstance(exc,Failure) else 'invalid_form'
                return self.send(409 if code=='product_busy' else 400,{'error':user_error(code),'code':code})
    return Handler


def main():
    from .local_storage import configure
    configure()
    parser=argparse.ArgumentParser(description='Høringsklar – lokal høringsassistent')
    parser.add_argument('--port',type=int,default=8501)
    parser.add_argument('--development',action='store_true',help='Codex-only durable 20-request allowance; not presentation usage')
    parser.add_argument('--open-browser',action='store_true');args=parser.parse_args()
    app=Application(development=args.development)
    try:server=LocalServer(('127.0.0.1',args.port),make_handler(app))
    except OSError:
        print(f'Kunne ikke åpne lokal port {args.port}. Lukk den gamle appen eller velg --port med et annet nummer.',file=sys.stderr)
        app.service.close();return 2
    url='http://127.0.0.1:'+str(server.server_port)
    print('Høringsklar: '+url,flush=True)
    if args.development:print('Autonom utvikling: varig kvote på 20 modellforespørsler. Presentasjonsstart har ikke denne kvoten.',flush=True)
    if args.open_browser:webbrowser.open(url)
    try:server.serve_forever(poll_interval=.2)
    except KeyboardInterrupt:pass
    finally:server.server_close();app.service.close()


if __name__=='__main__':raise SystemExit(main())
