"""PDF browser jobs, session isolation and single shared product-generation guard."""
import base64
import json
from pathlib import Path
import secrets
import threading
import time
import uuid
from .common import PROJECT_ROOT,Failure,sha,canonical
from .admission import require
from .product import RequestStop
from .pdf_document import POLICY,review_spec,admit_pdf
from .pdf_answer import answer

ERRORS={
 'pdf_review_required':'Velg et gjennomgått dokument og bekreft personvern, bruksrett og dekning før innlasting.',
 'pdf_no_readable_text':'Fant ingen lesbar tekst. Skannede PDF-er krever OCR, som ikke støttes her.',
 'pdf_file_limit':'Velg én PDF på høyst 8 MB.', 'pdf_page_limit':'PDF-en kan ha høyst 80 sider.',
 'pdf_encrypted':'Passordbeskyttede PDF-er støttes ikke.', 'pdf_invalid':'PDF-en kunne ikke leses sikkert.',
 'pdf_extraction_timeout':'Tekstuthentingen tok for lang tid og ble stoppet.',
 'pdf_text_limit':'PDF-en inneholder mer tekst enn denne første versjonen støtter.',
 'pdf_stream_limit':'En PDF-side er for stor eller komplisert for sikker tekstuthenting her.',
 'pdf_page_mapping_invalid':'Oppgi én opprinnelig PDF-side per side i valgt fil, som positive tall skilt med komma.',
 'pdf_excerpt_coverage_required':'Beskriv hvilke deler det gjennomgåtte utdraget dekker.',
 'pdf_question_size':'Skriv et spørsmål på 1–600 tegn.', 'pdf_document_unavailable':'Velg dokumentet på nytt i denne appøkten.',
 'pdf_context_limit':'Spørsmålet og kildeutdragene passer ikke i modellens kontekst. Ingen fullføring er sendt.',
 'pdf_quote_binding':'Kildebelegget kunne ikke knyttes til den valgte PDF-en. Svaret vises ikke.',
 'pdf_answer_citation':'Modellsvaret hadde ugyldige kildebelegg. Ingen godkjent PDF-besvarelse vises.',
 'pdf_answer_shape':'Modellsvaret kunne ikke godkjennes. Ingen ny forespørsel sendes automatisk.',
}


class PdfFeature:
    def __init__(self,app):self.app=app;self.states={};self.documents={};self.actions={};self.viewer={}

    def state(self,session):
        self.app.session(session)
        return self.states.setdefault(session,{'document_id':None,'job_id':None})

    def public_document(self,doc):
        return {k:v for k,v in doc.items() if k not in ('directory','passages','metadata')}

    def recover(self,session):
        with self.app.lock:
            state=self.state(session);doc=self.documents.get((session,state['document_id']));job=self.app.jobs.get(state['job_id'])
            return {'instance':self.app.instance,'document':self.public_document(doc) if doc else None,'job':self.public(job) if job else None}

    def begin(self,body,session,upload=False):
        action=body.get('action_id');require(isinstance(action,str) and 1<=len(action)<=80,'invalid_form')
        # Validate review before decoding/persisting an uploaded document.
        synthetic=upload and body.get('synthetic_example') is True
        if upload:
            review=review_spec(body,self.app.service.development,synthetic)
            if synthetic:
                manifest=json.loads((PROJECT_ROOT/'examples/pdf/synthetic-library.json').read_bytes())
                raw=(PROJECT_ROOT/'examples/pdf/synthetic-library.pdf').read_bytes();require(sha(raw)==manifest['sha256'],'pdf_example_changed')
                filename='synthetic-library.pdf'
            else:
                encoded=body.get('content_b64');require(isinstance(encoded,str) and len(encoded)<=10_666_668,'pdf_file_limit')
                try:raw=base64.b64decode(encoded,validate=True)
                except ValueError:raise Failure('pdf_invalid')
                filename=body.get('filename')
        with self.app.lock:
            state=self.state(session);key=(session,action)
            if key in self.actions:
                old=self.app.jobs[self.actions[key]];require(old['input_sha256']==sha(canonical(body)),'action_input_changed');return old
            if self.app.active and self.app.jobs[self.app.active]['status']=='running':raise Failure('product_busy')
            doc=self.documents.get((session,state['document_id']))
            if not upload:require(doc is not None and doc['id']==body.get('document_id'),'pdf_document_unavailable')
            ident=uuid.uuid4().hex;event=threading.Event()
            job={'id':ident,'kind':'pdf_extract' if upload else 'pdf_answer','status':'running','stage':'pdf_extract' if upload else 'pdf_answer',
                 'message':'Henter tekst fra PDF …' if upload else 'Finner kildeutdrag …','started':time.monotonic(),'event':event,
                 'answer':None,'input_sha256':sha(canonical(body)),'owner':session}
            self.app.jobs[ident]=job;self.actions[key]=ident;self.app.active=ident;state['job_id']=ident
            if upload:state['document_id']=None
        def work():
            try:
                stop=RequestStop(event,self.app.service.root)
                if upload:
                    value=admit_pdf(raw,filename,review,self.app.service.root,stop);stop.check()
                    cap=secrets.token_hex(24);value['viewer_url']='/pdf/'+cap+'/document.pdf'
                    with self.app.lock:
                        self.documents[(session,value['id'])]=value;self.viewer[cap]=value;state['document_id']=value['id']
                    job.update(status='saved',message='PDF-teksten er klar. Still ett spørsmål.')
                else:
                    value=answer(self.app.service,doc,body.get('question'),stop,lambda msg:job.update(message=msg))
                    job.update(answer=value,status=value['metadata']['status'],message='PDF-svaret er lagret.' if value['metadata']['status']=='saved' else value['metadata'].get('failure_code','pdf_processing_error'))
            except Exception as exc:
                code=str(exc) if isinstance(exc,Failure) else 'pdf_processing_error'
                job.update(status='cancelled' if code=='stop_requested' else 'failed',message=code)
        threading.Thread(target=work,daemon=True).start()
        return job

    def public(self,job):
        meta=job['answer']['metadata'] if job.get('answer') else None
        return {'id':job['id'],'kind':job['kind'],'stage':job['stage'],'status':job['status'],'message':job['message'],
                'elapsed':meta['elapsed_seconds'] if meta else round(time.monotonic()-job['started'],2),
                'result':job['answer']['result'] if job.get('answer') else None,'metadata':meta}
