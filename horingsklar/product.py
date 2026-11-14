"""Reusable notice -> local model -> validated, saved Norwegian review card."""
from datetime import datetime,timezone
import os
from pathlib import Path
import threading
import time
import uuid

from . import v2
from .admission import require
from .common import PROJECT_ROOT,Failure,canonical,code_fingerprint,reference_clock,sha
from .product_budget import CurrentDevelopmentJournal
from .product_selection import MODEL_METHOD,VERSION,adapt,messages,output_schema,packet_from_form,resolve_proposal,SUMMARY_SCHEMA,summary_messages,attach_summary
from .product_runtime import LocalModel,validate_response,wait_for
from .v2_io import write_artifact
from .product_render import markdown_card


class RequestStop:
    def __init__(self,event=None,root=PROJECT_ROOT):self.event=event or threading.Event();self.root=root
    def cancelled(self):return self.event.is_set() or (self.root/'STOP').exists() or os.environ.get('HORINGSKLAR_STOP')=='1'
    def check(self):require(not self.cancelled(),'stop_requested')


ERRORS={
    'source_listing_page':'Dette er oversiktssiden. Åpne en høring og lim inn lenken til den konkrete kunngjøringen.',
    'product_unsupported_audience_evidence':'Modellen valgte et sitat som ikke støtter en målgruppe. Ingen godkjent oversikt er laget. Se kilden og de tekniske detaljene.',
    'overview_submission_evidence':'Modellens svarinstruksjoner viser til et sitat uten leveringsinstruksjon. Ingen godkjent oversikt er laget. Bruk den offisielle kilden.',
    'overview_statement_evidence':'Modellens omtale mangler gyldige kildebelegg. Ingen godkjent oversikt er laget.',
    'overview_quote_binding':'Modellens sitat samsvarer ikke med kildebelegget. Ingen godkjent oversikt er laget.',
    'overview_summary_evidence':'Omtalen viser bare til en overskrift eller et ufullstendig tekstfragment. Ingen godkjent oversikt er laget.',
    'unsupported_source_url':'Bruk en HTTPS-lenke til en høringsside på innlandetfylke.no under /politikk/horinger/. Andre kilder og PDF støttes ikke ennå. Du kan lime inn et gjennomgått utdrag i stedet.',
    'source_private_destination':'Kilden peker ikke til en støttet offentlig nettadresse.',
    'source_fetch_failed':'Kunngjøringen kunne ikke hentes. Kontroller lenken og nettforbindelsen, eller lim inn teksten i stedet.',
    'source_fetch_timeout':'Hentingen tok for lang tid. Prøv senere eller lim inn et kortere, gjennomgått utdrag.',
    'source_unsupported_type':'Bare HTML-kunngjøringer støttes. PDF, vedlegg og komprimert innhold er ikke analysert. Lim inn et relevant utdrag i stedet.',
    'source_too_large':'Siden er for stor til å hentes her. Lim inn et kortere, gjennomgått utdrag i stedet.',
    'source_text_too_long':'Artikkelen er for lang. Ingen tekst er automatisk kuttet. Lim inn et kortere, gjennomgått utdrag.',
    'source_article_not_found':'Fant ikke en entydig kunngjøringsartikkel. Bruk tekstinnliming i stedet.',
    'source_redirect_limit':'Lenken videresender for mange ganger. Bruk den direkte offisielle lenken eller lim inn teksten.',
    'source_http_error':'Kilden svarte ikke med en tilgjengelig kunngjøring. Kontroller lenken eller lim inn teksten.',
    'source_encoding_error':'Teksten kunne ikke leses sikkert. Lim inn et gjennomgått utdrag i stedet.',
    'url_preview_unavailable':'Forhåndsvisningen er ikke tilgjengelig i denne appøkten. Hent lenken på nytt; ingen analyse er sendt.',
    'preview_privacy_confirmation_required':'Se over forhåndsvisningen, fjern personopplysninger og bekreft dette før analyse.',
    'preview_confirmation_stale':'Teksten er endret. Se over den nye forhåndsvisningen og bekreft den på nytt.',
    'model_assets_missing':'Modellen er ikke lastet ned. Kjør .venv\\Scripts\\python.exe scripts\\download_prototype.py i vanlig PowerShell.',
    'runtime_assets_missing':'Den lokale modellmotoren mangler. Kjør oppsettskriptet.',
    'privacy_pattern_flagged':'Teksten eller kildeopplysningene kan inneholde personopplysninger. Fjern dem og kontroller utdraget manuelt.',
    'human_review_incomplete':'Bekreft alle kontrollene for det reelle utdraget før analyse.',
    'synthetic_confirmation_required':'Bekreft at teksten er et eget syntetisk eksempel, eller velg reelt utdrag.',
    'real_source_requires_https_url':'Et reelt utdrag trenger en offentlig HTTPS-kildeadresse uten sporingsparametere.',
    'choose_input_kind':'Velg syntetisk tekst eller et reelt, gjennomgått utdrag.',
    'notice_exceeds_model_context':'Teksten har for mye evidens for modellens kontekst. Bruk et kortere, manuelt avgrenset utdrag.',
    'invalid_text_size':'Teksten må inneholde mellom 1 og 20 000 tegn.',
    'stop_requested':'Analysen er avbrutt. Ingen ny modellforespørsel sendes automatisk.',
    'request_timeout':'Modellen svarte ikke innen ti minutter. Forsøket er lagret som ufullført.',
    'product_busy':'En analyse pågår. Vent eller avbryt den først.',
    'stale_draft':'Teksten er endret i denne økten. Hent den nyeste teksten før en ny, bevisst analyse.',
    'action_input_changed':'Denne analysehandlingen tilhører en annen tekst. Ingen ny analyse er sendt.',
    'prototype_development_allowance_exhausted':'Utviklingskvoten er brukt. Presentasjonsappen har ikke denne levetidsgrensen.',
}


def user_error(code):return ERRORS.get(code,'Analysen kunne ikke godkjennes. Ingen faktakort er laget fra dette svaret. Se detaljer eller start en ny, bevisst analyse.')


def card_html(packet,book,result,method,elapsed,display_clock=None,metadata=None):
    from .presentation import html_card
    return html_card(packet,book,result,method,elapsed,display_clock,metadata)


class ProductService:
    def __init__(self,root=PROJECT_ROOT,model=None,development=False):
        self.root=root;self.model=model or LocalModel(root);self.development=development
        self.lock=threading.Lock();self.allowance=CurrentDevelopmentJournal(root)

    def completion(self,stage,chat,schema,validator,out,stop,progress,meta,run_id,prepared=None):
        out.mkdir(parents=True,exist_ok=True)
        item={'stage':stage,'status':'preparing','requests_sent':0,'requests_completed':0};meta.setdefault('stages',[]).append(item)
        intent=None;started=None
        try:
            write_artifact(out/'schema.json',schema);write_artifact(out/'messages.json',chat)
            request=prepared if prepared is not None else wait_for(lambda:self.model.prepare(chat,schema,stop,out),120,stop,self.model.close)
            item['prompt_tokens']=len(request['prompt']);meta.update(prompt_tokens=len(request['prompt']),model=self.model.info)
            stop.check()
            if self.development:
                intent=self.allowance.intent(run_id,stage);write_artifact(out/'development-reservation.json',intent)
            write_artifact(out/'request-intent.json',{'stage':stage,'run_id':run_id,'origin':meta['origin'],'policy':'one-local-request-per-pdf-question' if stage=='pdf_answer' else 'two-sequential-local-requests'})
            meta['model_calls']+=1;item.update(status='sent_or_unknown',requests_sent=None)
            started=time.monotonic();progress('Modellen svarer fra valgt PDF-tekst …' if stage=='pdf_answer' else 'Modellen velger fakta og kildetekst …' if stage=='facts' else 'Modellen skriver kort omtale fra valgt kildetekst …')
            response=wait_for(lambda:self.model.complete(request,out),600,stop,self.model.close)
            item.update(requests_sent=1,requests_completed=1);meta['requests_completed']+=1
            if intent:self.allowance.event(intent,'completed')
            write_artifact(out/'response.json',response)
            raw=validate_response(response,request,self.model.properties,__import__('json').loads((out/'slots.json').read_bytes()))
            write_artifact(out/'payload.bin',raw,raw=True);stop.check();value=validator(raw)
            item['status']='accepted'
            if intent:self.allowance.event(intent,'accepted')
            return value
        except (Failure,OSError,ValueError,TypeError,KeyError,RecursionError) as exc:
            code=str(exc) if isinstance(exc,Failure) else 'product_processing_error'
            item.update(status='failed',failure_code=code)
            if intent:self.allowance.event(intent,'unknown' if item['requests_sent'] is None else 'failed',code)
            write_artifact(out/'stage-failure.json',{'stage':stage,'code':code});raise
        finally:
            if started is not None:item['generation_seconds']=round(time.monotonic()-started,3)
            meta['requests_sent']=None if any(s['requests_sent'] is None for s in meta['stages']) else sum(s['requests_sent'] for s in meta['stages'])
            meta['generation_seconds']=sum(s.get('generation_seconds',0) for s in meta['stages'])
            write_artifact(out/'stage.json',item)

    def analyse(self,form,clock_text=None,stop=None,progress=lambda _:None,source_record=None):
        require(self.lock.acquire(blocking=False),'product_busy')
        stop=stop or RequestStop(root=self.root);start=time.monotonic()
        out=self.root/'runs/product'/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'-'+uuid.uuid4().hex[:8])
        meta={'schema_version':1,'type':'product-run','status':'processing','failure_code':None,
            'origin':'autonomous_development' if self.development else 'deliberate_user_action',
            'model_calls':0,'requests_sent':0,'requests_completed':0,'method':None,
            'engine_sha256':code_fingerprint(),'reference_clock':None,'elapsed_seconds':None}
        result=None;card=None
        try:
            out.mkdir(parents=True,exist_ok=False)
            stop.check();clock=reference_clock(clock_text or datetime.now(timezone.utc).isoformat())
            meta['reference_clock']=clock.isoformat()
            progress('Kontrollerer teksten …');packet=packet_from_form(form,clock,source_record,
                'agent_development' if self.development else 'user')
            write_artifact(out/'packet.json',packet)
            stop.check();book=v2.ledger(packet,clock);write_artifact(out/'ledger.json',book)
            mode=form.get('mode','model');require(mode in ('model','baseline'),'invalid_analysis_mode')
            if mode=='baseline':
                progress('Lager tydelig merket deterministisk referanse …')
                proposal=v2.baseline(book);result=v2.resolve(book,proposal,clock)
                meta['method']=proposal['method'];label='Deterministisk referanse · ingen modellkall'
            else:
                meta['method']=MODEL_METHOD
                schema=output_schema(book);chat=messages(packet,book,schema)
                self.model.start(stop,progress)
                proposal=self.completion('facts',chat,schema,lambda raw:adapt(raw,book),out,stop,progress,meta,out.name)
                result=resolve_proposal(book,proposal,clock)
                if result['summary_sources']:
                    try:self.completion('summary',summary_messages(book,result['summary_sources']),SUMMARY_SCHEMA,
                            lambda raw:attach_summary(raw,book,result),out/'summary',stop,progress,meta,out.name)
                    except (Failure,OSError,ValueError,TypeError,KeyError,RecursionError) as exc:
                        stop.check();result['summary_failure_code']=str(exc) if isinstance(exc,Failure) else 'product_processing_error'
                result['model_calls']=meta['model_calls']
                label=self.model.name+' · lokal modell'
            meta['validation_status']='summary_source_excerpt' if result.get('summary_status')=='source_excerpt' else 'draft_checks_passed_not_semantic_proof'
            if result.get('current_field_source_information'):meta['current_field_review']='model_selections_withheld_or_unresolved'
            if 'current_field_assessment' in result:write_artifact(out/'field-assessment.json',result['current_field_assessment'])
            stop.check();progress('Kontrollerer og lagrer …');write_artifact(out/'decision.json',proposal);write_artifact(out/'result.json',result)
            markdown=markdown_card(packet,book,result,meta)
            card=card_html(packet,book,result,label,time.monotonic()-start,metadata=meta)
            write_artifact(out/'card.md',markdown.encode('utf-8'),raw=True)
            write_artifact(out/'card.html',card.encode('utf-8'),raw=True)
            stop.check();meta['status']='saved'
        except (Failure,OSError,ValueError,TypeError,KeyError,RecursionError) as exc:
            code=str(exc) if isinstance(exc,Failure) else 'product_processing_error'
            meta.update(status='cancelled' if code=='stop_requested' else 'failed',failure_code=code)
            result=None;card=None
            write_artifact(out/'failure.json',{'code':code,'message':user_error(code)})
        finally:
            meta['elapsed_seconds']=round(time.monotonic()-start,3)
            try:
                write_artifact(out/'metadata.json',meta)
                write_artifact(out/'manifest.json',{p.relative_to(out).as_posix():sha(p.read_bytes()) for p in sorted(out.rglob('*')) if p.is_file() and p!=out/'manifest.json'})
            finally:self.lock.release()
        # Returning saved success only happens after all artifacts + manifest exist.
        progress('Kort og kildebelegg er lagret.' if meta['status']=='saved' else user_error(meta['failure_code']))
        return {'directory':str(out),'metadata':meta,'result':result,'card_html':card}

    def close(self):self.model.close()
