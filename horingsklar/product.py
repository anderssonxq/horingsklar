"""Reusable notice -> local model -> validated, saved Norwegian review card."""
from datetime import datetime,timezone
import html
import os
from pathlib import Path
import threading
import time
import uuid

from . import v2
from .admission import require
from .common import PROJECT_ROOT,Failure,canonical,code_fingerprint,reference_clock,sha
from .product_budget import DevelopmentAllowance
from .product_contract import MODEL_METHOD,VERSION,adapt,messages,output_schema,packet_from_form
from .product_runtime import LocalModel,validate_response,wait_for
from .v2_io import write_artifact
from .product_render import markdown_card


class RequestStop:
    def __init__(self,event=None,root=PROJECT_ROOT):self.event=event or threading.Event();self.root=root
    def cancelled(self):return self.event.is_set() or (self.root/'STOP').exists() or os.environ.get('HORINGSKLAR_STOP')=='1'
    def check(self):require(not self.cancelled(),'stop_requested')


ERRORS={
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


def card_html(packet,book,result,method,elapsed):
    esc=lambda x:html.escape(str(x),quote=True)
    evidence={c['id']:c for c in book['candidates']}
    selected=set()
    def links(ids):
        selected.update(ids)
        return ' '.join('<a class="source-link" href="#'+esc(i)+'">Vis kilde</a>' for i in ids)
    def date_text(part):
        if part['value']:return esc(part['value'])
        if 'missing_year' in part.get('reasons',[]):return 'År mangler i teksten'
        return 'Ikke oppgitt' if part['state']=='unspecified' else 'Uklart – må kontrolleres'
    def group(g):
        return '<span>'+date_text(g['date'])+'</span><small>'+('kl. '+date_text(g['time']) if g['time']['value'] else 'Klokkeslett ikke oppgitt' if g['time']['state']=='unspecified' else 'Uklart klokkeslett')+'</small>'+links(g['evidence'])
    def scalar(field,label):
        value=result[field]['label'] if field=='subject' else result[field]['value']
        absent='Ingen støttet emnekategori valgt' if field=='subject' else ('Ikke oppgitt' if result[field]['state']=='unspecified' else 'Uklart – må kontrolleres')
        return '<section class="fact"><h3>'+label+'</h3><p>'+esc(value or absent)+'</p>'+links(result[field]['evidence'])+'</section>'
    r=['<article class="review-card"><div class="card-top"><span class="eyebrow">KONTROLLUTKAST</span><span class="badge">Menneskelig gjennomgang kreves</span></div>',
       '<h2>'+esc(packet['sources'][0]['locator'])+'</h2>',
       '<p class="muted">'+esc('Syntetisk eksempel' if packet['input_kind']=='SYNTHETIC' else 'Reelt, bruker-gjennomgått utdrag')+' · '+esc(method)+f' · {elapsed:.1f} sekunder</p>',
       '<section class="deadline"><h3>Svarfrist</h3>'+group(result['deadline'])+'</section>',
       '<div class="facts">'+scalar('audience','Hvem er høringen rettet mot?')+scalar('case_reference','Saksreferanse')+scalar('subject','Emnekategori')+'</div>',
       '<section class="fact"><h3>Møter og andre hendelser</h3>']
    roles={'meeting':'Møte','site_visit':'Befaring','webinar':'Webinar','publication':'Publisering'}
    if not result['events']:r.append('<p>Ingen entydig hendelsesdato valgt.</p>')
    for event in result['events']:r.append('<div class="event"><b>'+roles[event['role']]+'</b>'+group(event)+'</div>')
    r.append('</section><section class="fact"><h3>Deltakere på arrangement</h3>')
    if not result['event_audience']:r.append('<p>Ikke oppgitt.</p>')
    for attendee in result['event_audience']:r.append('<p>'+esc(attendee['wording'])+' '+links([attendee['evidence']])+'</p>')
    r.append('</section>')
    warnings=['Dette er et kildebasert kontrollutkast. Kontroller frist, målgruppe og alle kildebelegg før bruk.',
              'Emnekatalogen er en utviklingskatalog; menneskelig kataloggjennomgang gjenstår.']
    if result['status']!='ready_for_review':warnings.insert(0,'Noen opplysninger mangler eller er uklare. Utkastet krever særlig kontroll.')
    if result['unassigned_dates']:warnings.append('Én eller flere datoer har uavklart rolle. Se kildeteksten.')
    if result['publication_dates']:
        r.append('<details><summary>Publiseringsdatoer</summary>')
        for event in result['publication_dates']:r.append('<p>'+group(event)+'</p>')
        r.append('</details>')
    r.append('<div class="warnings"><h3>Før du bruker kortet</h3><ul>'+''.join('<li>'+esc(w)+'</li>' for w in warnings)+'</ul></div>')
    r.append('<details open class="evidence"><summary>Kildebelegg · eksakte passasjer</summary>')
    # Every selected fact links to an actual exact candidate quote/context.
    for ident in sorted(selected,key=lambda i:evidence[i]['start']):
        c=evidence[ident]
        r.append('<section id="'+esc(ident)+'" class="quote"><blockquote>'+esc(c['quote'])+'</blockquote><details><summary>Sammenheng i kilden</summary><pre>'+esc(c['context'])+'</pre></details></section>')
    r.append('</details><details><summary>Hele utdraget</summary><pre>'+esc(packet['sources'][0]['text'])+'</pre></details></article>')
    return ''.join(r)


class ProductService:
    def __init__(self,root=PROJECT_ROOT,model=None,development=False):
        self.root=root;self.model=model or LocalModel(root);self.development=development
        self.lock=threading.Lock();self.allowance=DevelopmentAllowance(root)

    def analyse(self,form,clock_text=None,stop=None,progress=lambda _:None):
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
            progress('Kontrollerer teksten …');packet=packet_from_form(form,clock)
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
                write_artifact(out/'schema.json',schema);write_artifact(out/'messages.json',chat)
                self.model.start(stop,progress)
                progress('Formaterer tekst og måler modellens faktiske tokenantall …')
                request=wait_for(lambda:self.model.prepare(chat,schema,stop,out),120,stop,self.model.close)
                meta.update(prompt_tokens=len(request['prompt']),model=self.model.info)
                stop.check()
                if self.development:write_artifact(out/'development-reservation.json',self.allowance.reserve(out.name))
                write_artifact(out/'request-intent.json',{'request':'one completion','run_id':out.name,'origin':meta['origin'],'budget_consumed':self.development})
                meta.update(model_calls=1,requests_sent=None)
                progress('Modellen tolker høringen lokalt …')
                gen_start=time.monotonic()
                response=wait_for(lambda:self.model.complete(request,out),600,stop,self.model.close)
                meta.update(generation_seconds=time.monotonic()-gen_start,requests_sent=1,requests_completed=1)
                require(isinstance(response,dict),'runtime_response_shape')
                meta.update(
                    generated_tokens=response.get('tokens_predicted'),stop_reason=response.get('stop_type'),truncated=response.get('truncated'))
                write_artifact(out/'response.json',response)
                progress('Validerer modellsvaret mot kilden …');stop.check()
                payload=validate_response(response,request,self.model.properties, __import__('json').loads((out/'slots.json').read_bytes()))
                write_artifact(out/'payload.bin',payload,raw=True)
                proposal=adapt(payload,book)
                result=v2.resolve(book,proposal,clock,version=VERSION,methods=(MODEL_METHOD,),model_calls=1)
                label=self.model.name+' · lokal modell'
            stop.check();write_artifact(out/'decision.json',proposal);write_artifact(out/'result.json',result)
            markdown=markdown_card(packet,book,result,meta)
            card=card_html(packet,book,result,label,time.monotonic()-start)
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
                write_artifact(out/'manifest.json',{p.name:sha(p.read_bytes()) for p in sorted(out.iterdir()) if p.name!='manifest.json'})
            finally:self.lock.release()
        # Returning saved success only happens after all artifacts + manifest exist.
        progress('Kort og kildebelegg er lagret.' if meta['status']=='saved' else user_error(meta['failure_code']))
        return {'directory':str(out),'metadata':meta,'result':result,'card_html':card}

    def close(self):self.model.close()
