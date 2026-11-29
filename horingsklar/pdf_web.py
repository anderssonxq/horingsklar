"""PDF browser jobs, session isolation and single shared product-generation guard."""
import base64
import json
from pathlib import Path
import secrets
import threading
import time
import uuid
import shutil
from .common import PROJECT_ROOT,Failure,sha,canonical
from .admission import require
from .product import RequestStop,user_error
from .pdf_document import POLICY,review_spec,admit_pdf,intake_pdf,store_pdf
from .pdf_policy import limits
from .pdf_answer import answer
from .pdf_privacy import PrivacyPatternFailure,safe_diagnostics

ERRORS={
 'pdf_preparation_failed':'Dokumentmetadata kunne ikke klargjøres. Ingen PDF er tatt i bruk.',
 'pdf_preparation_integrity':'Klargjøringen kunne ikke bekrefte uendret sideinnhold og struktur. PDF-en er ikke tatt i bruk.',
 'pdf_preparation_unsupported':'PDF-strukturen støttes ikke for klargjøring. Signaturer, skjemaer, aktivt innhold og metadata utenfor dokumentnivå støttes ikke. Ingenting er tatt i bruk.',
 'pdf_preparation_expired':'Klargjøringen er utløpt eller erstattet. Velg filen på nytt og gjennomgå den klargjorte PDF-en.',
 'pdf_preparation_binding':'Bekreftelsen gjelder ikke denne klargjorte PDF-en. Åpne og kontroller riktig fil på nytt.',
 'pdf_review_required':'Åpne den klargjorte PDF-en og bekreft faktisk gjennomgang av personvern, bruksrett og dekning før bruk.',
 'pdf_no_readable_text':'Fant ingen lesbar tekst. Skannede PDF-er krever OCR, som ikke støttes her.',
 'pdf_file_limit':f"Velg én PDF på høyst {POLICY['max_file_bytes']:,} byte ({POLICY['max_file_bytes']//1_000_000} MB). Bruk et mindre, gjennomgått utdrag.",
 'pdf_page_limit':f"PDF-en kan ha høyst {POLICY['max_pages']} fysiske sider. Velg et kortere, gjennomgått utdrag; ingen sider er automatisk utelatt.",
 'pdf_encrypted':'Passordbeskyttede PDF-er støttes ikke.', 'pdf_invalid':'PDF-en kunne ikke leses sikkert.',
 'pdf_extraction_timeout':f"Klargjøring og tekstuthenting ble stoppet etter {POLICY['extraction_seconds']} sekunder. Prøv et mindre, gjennomgått tekstutdrag.",
 'pdf_text_limit':f"PDF-en overstiger {POLICY['max_total_chars']:,} teksttegn totalt. Velg et kortere, gjennomgått utdrag.",
 'pdf_page_text_limit':f"En side overstiger {POLICY['max_page_chars']:,} teksttegn. Velg et enklere, gjennomgått utdrag.",
 'pdf_extraction_result_limit':f"Resultatet fra tekstuthentingen overstiger {POLICY['max_extract_result_bytes']:,} byte. Velg et mindre, gjennomgått utdrag.",
 'pdf_stream_limit':f"En side eller PDF-strøm overstiger kompleksitetsgrensen på {POLICY['max_stream_bytes']:,} utpakkede byte. Velg en enklere tekst-PDF eller et gjennomgått utdrag.",
 'pdf_page_mapping_invalid':f"Oppgi én opprinnelig PDF-side per valgt side, skilt med komma (høyst {POLICY['max_pages']} tall, hvert høyst {POLICY['max_original_page_number']}).",
 'pdf_review_invalid':'Beskriv dekningen med høyst 500 tegn og bruk den oppgitte sidemappingen.',
 'pdf_upload_metadata_limit':'Filopplysningene er for store. Bruk et kort filnavn, en kort dekningsbeskrivelse og bare nødvendig sidemapping.',
 'pdf_excerpt_coverage_required':'Beskriv hvilke deler det gjennomgåtte utdraget dekker.',
 'pdf_question_size':'Skriv et spørsmål på 1–600 tegn.', 'pdf_document_unavailable':'Velg dokumentet på nytt i denne appøkten.',
 'pdf_context_limit':'Spørsmålet og kildeutdragene passer ikke i modellens kontekst. Ingen fullføring er sendt.',
 'pdf_quote_binding':'Kildebelegget kunne ikke knyttes til den valgte PDF-en. Svaret vises ikke.',
 'pdf_answer_citation':'Modellsvaret hadde ugyldige kildebelegg. Ingen godkjent PDF-besvarelse vises.',
 'pdf_answer_shape':'Modellsvaret kunne ikke godkjennes. Ingen ny forespørsel sendes automatisk.',
}


def pdf_error(code):
    if code=='privacy_pattern_flagged':
        return ('Automatisk kontroll fant et mønster som kan være personopplysninger. '
                'Kontroller det angitte stedet manuelt. Dette er et mønsterutslag, ikke en full vurdering av personvern.')
    return ERRORS.get(code,user_error(code))


def decode_upload(body):
    encoded=body.get('content_b64')
    require(isinstance(encoded,str) and len(encoded)<=limits()['max_base64_chars'],'pdf_file_limit')
    try:raw=base64.b64decode(encoded,validate=True)
    except (ValueError,UnicodeError):raise Failure('pdf_invalid')
    require(0<len(raw)<=POLICY['max_file_bytes'],'pdf_file_limit')
    return raw,body.get('filename')


class PdfFeature:
    def __init__(self,app):self.app=app;self.states={};self.documents={};self.actions={};self.viewer={};self.prepared={}

    def discard_prepared(self,session):
        value=self.prepared.pop(session,None)
        if value:
            self.viewer.pop(value['cap'],None)
            try:shutil.rmtree(value['directory'])  # Only a directory created by this attempt.
            except FileNotFoundError:pass

    def expire_prepared(self,session,ident):
        with self.app.lock:
            value=self.prepared.get(session)
            if value and value['preparation_id']==ident:self.discard_prepared(session)

    def close(self):
        with self.app.lock:
            for session in list(self.prepared):self.discard_prepared(session)

    def prepared_public(self,value):
        return {k:value[k] for k in ('preparation_id','sha256','filename','bytes','viewer_url','preparation','pages','elapsed_seconds')}

    def state(self,session):
        self.app.session(session)
        return self.states.setdefault(session,{'document_id':None,'job_id':None})

    def public_document(self,doc):
        result={k:v for k,v in doc.items() if k not in ('directory','passages','metadata','pages')}
        result['pages']=[{k:v for k,v in page.items() if k!='text'} for page in doc['pages']]
        return result

    def limits(self):return limits()

    def page(self,session,ident,number):
        self.app.session(session);doc=self.documents.get((session,ident))
        require(doc is not None and len(number)<=len(str(POLICY['max_pages'])) and number.isascii() and number.isdigit()
            and 1<=int(number)<=len(doc['pages']),'pdf_document_unavailable')
        return {'document_id':doc['id'],'document_sha256':doc['sha256'],**doc['pages'][int(number)-1]}

    def upload_input(self,body):
        # Production admission has no configurable synthetic upload bypass.
        synthetic=body.get('synthetic_example') is True
        review=review_spec(body,self.app.service.development,True) if synthetic else {'kind':'pending_prepared_review','human_review':None}
        if synthetic:
            manifest=json.loads((PROJECT_ROOT/'examples/pdf/synthetic-library.json').read_bytes())
            raw=(PROJECT_ROOT/'examples/pdf/synthetic-library.pdf').read_bytes()
            require(sha(raw)==manifest['sha256'],'pdf_example_changed')
            return raw,'synthetic-library.pdf',review
        raw,filename=decode_upload(body)
        return raw,filename,review

    def recover(self,session):
        with self.app.lock:
            state=self.state(session);doc=self.documents.get((session,state['document_id']));job=self.app.jobs.get(state['job_id'])
            pending=self.prepared.get(session)
            return {'instance':self.app.instance,'document':self.public_document(doc) if doc else None,
                'prepared':self.prepared_public(pending) if pending else None,'job':self.public(job) if job else None}

    def begin(self,body,session,upload=False,confirm=False):
        action=body.get('action_id');require(isinstance(action,str) and 1<=len(action)<=80,'invalid_form')
        # Preparation may precede review; only an explicit later confirmation admits.
        if upload:
            require(len(canonical({k:v for k,v in body.items() if k!='content_b64'}))<=POLICY['upload_metadata_bytes'],'pdf_upload_metadata_limit')
            raw,filename,review=self.upload_input(body)
        with self.app.lock:
            state=self.state(session);key=(session,action)
            if key in self.actions:
                old=self.app.jobs[self.actions[key]];require(old['input_sha256']==sha(canonical(body)),'action_input_changed');return old
            if self.app.active and self.app.jobs[self.app.active]['status']=='running':raise Failure('product_busy')
            doc=self.documents.get((session,state['document_id']))
            pending=self.prepared.get(session) if confirm else None
            if confirm:
                require(pending is not None,'pdf_preparation_expired')
                require(pending['preparation_id']==body.get('preparation_id') and pending['sha256']==body.get('prepared_sha256'),'pdf_preparation_binding')
                review=review_spec({**body,'filename':pending['filename']},self.app.service.development)
                review['human_review']['preparation_id']=pending['preparation_id']
                require(sha((Path(pending['directory'])/'document.pdf').read_bytes())==pending['sha256'],'pdf_preparation_binding')
            if not upload and not confirm:require(doc is not None and doc['id']==body.get('document_id'),'pdf_document_unavailable')
            ident=uuid.uuid4().hex;event=threading.Event()
            job={'id':ident,'kind':'pdf_extract' if upload or confirm else 'pdf_answer','status':'running','stage':'pdf_prepare' if upload else 'pdf_review' if confirm else 'pdf_answer',
                 'message':'Klargjør PDF …' if upload else 'Kontrollerer gjennomgang og lagrer PDF …' if confirm else 'Finner kildeutdrag …','started':time.monotonic(),'event':event,
                 'answer':None,'input_sha256':sha(canonical(body)),'owner':session}
            self.app.jobs[ident]=job;self.actions[key]=ident;self.app.active=ident;state['job_id']=ident
            if upload:
                state['document_id']=None;self.discard_prepared(session)
        def work():
            unpublished_directory=None
            try:
                stop=RequestStop(event,self.app.service.root)
                if upload and review['kind']=='pending_prepared_review':
                    prepared,data,elapsed,size=intake_pdf(raw,filename,self.app.service.root,stop,lambda msg:job.update(message=msg),prepare=True)
                    stop.check();cap=secrets.token_hex(24)
                    directory=self.app.service.root/'tmp/pdf-review'/uuid.uuid4().hex;directory.mkdir(parents=True)
                    try:
                        (directory/'document.pdf').write_bytes(prepared);stop.check()
                        value={'preparation_id':uuid.uuid4().hex,'sha256':sha(prepared),'filename':filename,'bytes':len(prepared),
                            'preparation':data['preparation'],'pages':[{k:v for k,v in p.items() if k!='text'} for p in data['pages']],
                            'viewer_url':'/pdf/'+cap+'/document.pdf','directory':str(directory),'cap':cap,'data':data,
                            'elapsed_seconds':elapsed,'extraction_result_bytes':size}
                        with self.app.lock:
                            stop.check();self.prepared[session]=value;self.viewer[cap]=value
                    except Exception:
                        shutil.rmtree(directory);raise
                    timer=threading.Timer(POLICY['prepared_review_seconds'],self.expire_prepared,args=(session,value['preparation_id']));timer.daemon=True;timer.start()
                    job.update(status='saved',message='PDF-en er klargjort. Åpne og gjennomgå den før du bekrefter.')
                elif upload or confirm:
                    if confirm:
                        value=store_pdf((Path(pending['directory'])/'document.pdf').read_bytes(),pending['filename'],review,
                            pending['data'],self.app.service.root,stop,pending['elapsed_seconds'],pending['extraction_result_bytes'])
                    else:value=admit_pdf(raw,filename,review,self.app.service.root,stop,lambda msg:job.update(message=msg))
                    unpublished_directory=value['directory']
                    cap=secrets.token_hex(24);value['viewer_url']='/pdf/'+cap+'/document.pdf'
                    with self.app.lock:
                        stop.check()
                        if confirm:self.discard_prepared(session)
                        self.documents[(session,value['id'])]=value;self.viewer[cap]=value;state['document_id']=value['id']
                        unpublished_directory=None
                    job.update(status='saved',message='PDF-teksten er klar. Still ett spørsmål.')
                else:
                    value=answer(self.app.service,doc,body.get('question'),stop,lambda msg:job.update(message=msg))
                    code=value['metadata'].get('failure_code','pdf_processing_error')
                    job.update(answer=value,status=value['metadata']['status'],message='PDF-svaret er lagret.' if value['metadata']['status']=='saved' else pdf_error(code))
            except Exception as exc:
                if unpublished_directory:shutil.rmtree(unpublished_directory)
                if confirm:
                    with self.app.lock:self.discard_prepared(session)
                code=str(exc) if isinstance(exc,Failure) else 'pdf_processing_error'
                if isinstance(exc,PrivacyPatternFailure):job['privacy_diagnostics']=exc.diagnostics
                job.update(status='cancelled' if code=='stop_requested' else 'failed',failure_code=code,
                    message='PDF-handlingen er avbrutt. Ingen forespørsel gjentas automatisk.' if code=='stop_requested' else pdf_error(code))
        threading.Thread(target=work,daemon=True).start()
        return job

    def public(self,job):
        meta=job['answer']['metadata'] if job.get('answer') else None
        return {'id':job['id'],'kind':job['kind'],'stage':job['stage'],'status':job['status'],'message':job['message'],
                'elapsed':meta['elapsed_seconds'] if meta else round(time.monotonic()-job['started'],2),
                'result':job['answer']['result'] if job.get('answer') else None,'metadata':meta,
                'privacy_diagnostics':safe_diagnostics(job.get('privacy_diagnostics') or (meta.get('privacy_diagnostics') if meta else None)),
                'failure_code':job.get('failure_code') or (meta.get('failure_code') if meta else None)}
