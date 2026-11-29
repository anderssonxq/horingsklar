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
from .product import card_html
from .presentation import view
from .calendar_export import export_calendar
from .presentation_time import display_clock

LISTING_URL='https://innlandetfylke.no/politikk/horinger/'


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
        self.fetch_events={}
        from .pdf_web import PdfFeature
        self.pdf=PdfFeature(self)

    def session(self,ident):
        if not ident or len(ident)>80 or not all(c.isalnum() or c=='-' for c in ident):raise Failure('invalid_form')
        return self.sessions.setdefault(ident,{'revision':0,'form':None,'example':'','job_id':None,'fetch':None})

    def fetch(self,body,session_id):
        revision=body.get('revision');url=body.get('url')
        if type(revision) is not int or revision<1:raise Failure('invalid_form')
        if url==LISTING_URL:raise Failure('source_listing_page')
        from .official_source import validate_url
        validate_url(url)
        from .admission import privacy_backstop
        privacy_backstop(url)
        RequestStop(root=self.service.root).check()
        with self.lock:
            session=self.session(session_id)
            if revision<=session['revision']:raise Failure('stale_draft')
            if self.active and self.jobs[self.active]['status']=='running':raise Failure('product_busy')
            if session_id in self.fetch_events:self.fetch_events[session_id].set()
            event=threading.Event();self.fetch_events[session_id]=event
            session.update(revision=revision,form={'input_route':'url','fetch_url':url},job_id=None,
                           fetch={'status':'running','stage':'fetch','message':'Henter kunngjøringen …'})
        def work():
            try:
                record=self.fetcher(url);RequestStop(event,self.service.root).check();ident=uuid.uuid4().hex
                with self.lock:
                    if event.is_set() or session['revision']!=revision:return
                    self.previews[ident]={'session':session_id,'record':record}
                    session.update(form={'input_route':'url','kind':'OFFICIAL_URL','preview_id':ident,
                        'fetch_url':url,'title':record['title'],'text':record['text'],'url':record['source_url'],
                        'publisher':record['publisher'],'mode':'model','privacy_confirm':False,'confirmed_revision':None,
                        'source_details':{**{k:record[k] for k in ('source_url','publisher','retrieved_at','preprocessing','attachments_analyzed')},'attachments':record['attachments']}},
                        fetch={'status':'saved','stage':'review','message':'Klar for gjennomgang'})
            except (Failure,OSError,ValueError,KeyError) as exc:
                code=str(exc) if isinstance(exc,Failure) else 'source_fetch_failed'
                with self.lock:
                    if session['revision']==revision:session['fetch']={'status':'cancelled' if event.is_set() else 'failed','message':user_error(code),'code':code}
        threading.Thread(target=work,daemon=True).start()
        return self.recover(session_id)

    def cancel_fetch(self,ident):
        with self.lock:
            if ident in self.fetch_events:self.fetch_events[ident].set()
            session=self.session(ident)
            if session.get('fetch',{} ) and session['fetch']['status']=='running':session['fetch']={'status':'cancelled','message':'Hentingen er avbrutt.'}
        return {'cancel_requested':True}

    def draft(self,ident,body):
        revision=body.get('revision');form=body.get('form');example=body.get('example','')
        if type(revision) is not int or revision<1 or not isinstance(form,dict) or not isinstance(example,str) or len(example)>80:
            raise Failure('invalid_form')
        with self.lock:
            session=self.session(ident)
            if revision>session['revision']:
                if ident in self.fetch_events:self.fetch_events[ident].set()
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
            job={'id':ident,'status':'running','stage':'prepare','message':'Klargjør analysen …','started':time.monotonic(),
                 'event':event,'answer':None,'form':copy.deepcopy(form)}
            self.jobs[ident]=job;self.actions[key]=ident;self.active=ident
            if session is not None:
                session.update(revision=revision,form=copy.deepcopy(form),example=body.get('example',''),job_id=ident)
        def work():
            def progress(message):
                stage='facts' if message.startswith('Modellen velger') else 'summary' if message.startswith('Modellen skriver') else 'save' if message.startswith('Kontrollerer og lagrer') else 'prepare'
                job.update(message=message,stage=stage)
            try:
                analysis_form=copy.deepcopy(form)
                if record is not None:analysis_form['draft_revision']=revision
                options={'source_record':record} if record is not None else {}
                answer=self.service.analyse(analysis_form,stop=RequestStop(event,self.service.root),progress=progress,**options)
                job.update(answer=answer,status=answer['metadata']['status'])
            except Exception:
                job.update(status='failed',message='Kortet kunne ikke lagres. Ingen lagret suksess er rapportert.')
        threading.Thread(target=work,daemon=True).start()
        return job

    def public(self,job):
        if job.get('kind','').startswith('pdf_'):return self.pdf.public(job)
        answer=job['answer'];meta=answer['metadata'] if answer else None
        card=None;display=None
        if answer and job['status']=='saved':
            folder=Path(answer['directory']);packet=json.loads((folder/'packet.json').read_bytes());book=json.loads((folder/'ledger.json').read_bytes())
            now=display_clock();display=view(packet,book,answer['result'],now)
            method=meta.get('model',{}).get('model_name',meta['method']) if meta['model_calls'] else 'Deterministisk referanse · ingen modellkall'
            card=card_html(packet,book,answer['result'],method,meta['elapsed_seconds'],display_clock=now,metadata=meta)
        return {'id':job['id'],'status':job['status'],'message':job['message'],
            'stage':job.get('stage'),'display':display,
            'elapsed':round(time.monotonic()-job['started'],1) if not meta else meta['elapsed_seconds'],
            'card_html':card,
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
            if path=='/app.css':return self.send(200,(PROJECT_ROOT/'web/app.css').read_bytes(),'text/css; charset=utf-8')
            if path=='/pdf.js':return self.send(200,(PROJECT_ROOT/'web/pdf.js').read_bytes(),'text/javascript; charset=utf-8')
            if path=='/examples/synthetic-library.pdf':return self.send(200,(PROJECT_ROOT/'examples/pdf/synthetic-library.pdf').read_bytes(),'application/pdf')
            if path.startswith('/pdf/'):
                parts=path.split('/');doc=app.pdf.viewer.get(parts[2]) if len(parts)==4 and parts[3]=='document.pdf' else None
                if doc:
                    try:raw=(Path(doc['directory'])/'document.pdf').read_bytes()
                    except OSError:return self.send(404,{'error':'PDF-en er ikke tilgjengelig i denne økten.'})
                    from .common import sha
                    if sha(raw)==doc['sha256']:return self.send(200,raw,'application/pdf')
                return self.send(404,{'error':'PDF-en er ikke tilgjengelig i denne økten.'})
            if not self.authenticated():return self.send(403,{'error':'Åpne appen på den lokale startadressen.'})
            if path=='/api/pdf/limits':return self.send(200,app.pdf.limits())
            page_parts=path.split('/')
            if len(page_parts)==7 and page_parts[1:4]==['api','pdf','documents'] and page_parts[5]=='pages':
                try:return self.send(200,app.pdf.page(self.headers.get('X-Horingsklar-Session'),page_parts[4],page_parts[6]))
                except Failure:return self.send(404,{'error':'PDF-siden er ikke tilgjengelig i denne økten.'})
            if path=='/api/pdf/session':
                try:return self.send(200,app.pdf.recover(self.headers.get('X-Horingsklar-Session')))
                except Failure:return self.send(400,{'error':'Ugyldig nettleserøkt.'})
            if path=='/api/session':
                try:return self.send(200,app.recover(self.headers.get('X-Horingsklar-Session')))
                except Failure:return self.send(400,{'error':'Ugyldig nettleserøkt.'})
            if path=='/api/examples':return self.send(200,json.loads((PROJECT_ROOT/'examples/notices.json').read_bytes()))
            if path=='/api/model':return self.send(200,{'name':app.service.model.name,**app.service.model.status(),
                'development':app.service.development,'development_requests':app.service.allowance.used() if app.service.development else None})
            parts=path.split('/')
            if len(parts)>=4 and parts[1:3]==['api','jobs'] and parts[3] in app.jobs:
                job=app.jobs[parts[3]]
                if job.get('kind','').startswith('pdf_'):
                    if job['owner']!=self.headers.get('X-Horingsklar-Session'):return self.send(404,{'error':'Ukjent PDF-handling.'})
                    if len(parts)==4:return self.send(200,app.pdf.public(job))
                    if len(parts)==5 and parts[4]=='json' and job['status']=='saved' and job.get('answer'):
                        return self.send(200,job['answer'])
                    return self.send(404,{'error':'PDF-resultatet er ikke tilgjengelig.'})
                if len(parts)==4:return self.send(200,app.public(job))
                if len(parts)==5 and job['status']=='saved':
                    folder=Path(job['answer']['directory'])
                    if parts[4]=='markdown':
                        # Render a new standalone export; never overwrite saved historical cards.
                        data={name:json.loads((folder/(name+'.json')).read_bytes()) for name in ('packet','ledger','result','metadata')}
                        return self.send(200,markdown_card(data['packet'],data['ledger'],data['result'],data['metadata']).encode('utf-8'),'text/markdown; charset=utf-8')
                    if parts[4]=='json':
                        names=('packet','ledger','decision','result','metadata')
                        data={k:json.loads((folder/(k+'.json')).read_bytes()) for k in names}
                        data['display']=view(data['packet'],data['ledger'],data['result'])
                        return self.send(200,data)
                if len(parts)==6 and parts[4]=='calendar' and job['status']=='saved':
                    folder=Path(job['answer']['directory'])
                    data={k:json.loads((folder/(k+'.json')).read_bytes()) for k in ('packet','result')}
                    try:content=export_calendar(data['packet'],data['result'],parts[5])
                    except Failure:return self.send(400,{'error':'Dato eller klokkeslett er ikke entydig nok for kalendereksport.'})
                    return self.send(200,content,'text/calendar; charset=utf-8')
            return self.send(404,{'error':'Fant ikke det lagrede kortet.'})
        def do_POST(self):
            if not self.authenticated():return self.send(403,{'error':'Ugyldig lokal forespørsel.'})
            origin=self.headers.get('Origin')
            if origin and origin not in ('http://127.0.0.1:'+str(self.server.server_port),'http://localhost:'+str(self.server.server_port)):
                return self.send(403,{'error':'Ugyldig opprinnelse.'})
            try:
                path=urlsplit(self.path).path
                length=int(self.headers.get('Content-Length','0'))
                if path=='/api/pdf/upload':
                    if not 0<length<=app.pdf.limits()['max_upload_body_bytes']:raise Failure('pdf_file_limit')
                elif not 0<length<=65536:raise Failure('input_too_large')
                body=json.loads(self.rfile.read(length).decode('utf-8'),object_pairs_hook=no_duplicates)
                if path in ('/api/pdf/upload','/api/pdf/ask','/api/pdf/confirm'):
                    return self.send(202,app.pdf.public(app.pdf.begin(body,self.headers.get('X-Horingsklar-Session'),upload=path.endswith('upload'),**({'confirm':True} if path.endswith('confirm') else {}))))
                if path=='/api/session':return self.send(200,app.draft(self.headers.get('X-Horingsklar-Session'),body))
                if path=='/api/fetch':return self.send(202,app.fetch(body,self.headers.get('X-Horingsklar-Session')))
                if path=='/api/cancel-fetch':return self.send(200,app.cancel_fetch(self.headers.get('X-Horingsklar-Session')))
                if path=='/api/analyse':return self.send(202,app.public(app.begin(body,self.headers.get('X-Horingsklar-Session'))))
                if path=='/api/shutdown':
                    for job in list(app.jobs.values()):job['event'].set()
                    threading.Thread(target=self.server.shutdown,daemon=True).start()
                    return self.send(200,{'shutdown_requested':True})
                if path.startswith('/api/cancel/'):
                    ident=path.rsplit('/',1)[-1]
                    if ident in app.jobs:
                        job=app.jobs[ident]
                        if job.get('kind','').startswith('pdf_') and job['owner']!=self.headers.get('X-Horingsklar-Session'):return self.send(404,{'error':'Ukjent PDF-handling.'})
                        job['event'].set();return self.send(200,{'cancel_requested':True})
                return self.send(404,{'error':'Ukjent handling.'})
            except (Failure,ValueError,TypeError,KeyError) as exc:
                code=str(exc) if isinstance(exc,Failure) else 'invalid_form'
                from .pdf_web import ERRORS as PDF_ERRORS
                payload={'error':PDF_ERRORS.get(code,user_error(code)),'code':code}
                if path.startswith('/api/pdf/'):
                    from .pdf_web import pdf_error
                    from .pdf_privacy import PrivacyPatternFailure,safe_diagnostics
                    payload['error']=pdf_error(code)
                    if isinstance(exc,PrivacyPatternFailure):payload['privacy_diagnostics']=safe_diagnostics(exc.diagnostics)
                return self.send(409 if code=='product_busy' else 400,payload)
    return Handler


def main():
    from .local_storage import configure
    configure()
    parser=argparse.ArgumentParser(description='Høringsklar – lokal høringsassistent')
    parser.add_argument('--port',type=int,default=8501)
    parser.add_argument('--development',action='store_true',help='Append-only local development tracking under current policy')
    parser.add_argument('--backend',choices=('auto','vulkan','cpu'),default=None)
    parser.add_argument('--device',help='An enumerated Vulkan ID or unique device-name substring')
    parser.add_argument('--open-browser',action='store_true');args=parser.parse_args()
    import os
    if args.backend:os.environ['HORINGSKLAR_BACKEND']=args.backend
    if args.device:os.environ['HORINGSKLAR_DEVICE']=args.device
    app=Application(development=args.development)
    try:server=LocalServer(('127.0.0.1',args.port),make_handler(app))
    except OSError:
        print(f'Kunne ikke åpne lokal port {args.port}. Lukk den gamle appen eller velg --port med et annet nummer.',file=sys.stderr)
        app.service.close();return 2
    url='http://127.0.0.1:'+str(server.server_port)
    print('Høringsklar: '+url,flush=True)
    if args.development:print('Autonom utvikling: append-only forsøkssporing, to lokale steg per analyse, ingen levetidskvote.',flush=True)
    if args.open_browser:webbrowser.open(url)
    try:server.serve_forever(poll_interval=.2)
    except KeyboardInterrupt:pass
    finally:server.server_close();app.pdf.close();app.service.close()


if __name__=='__main__':raise SystemExit(main())
