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
from .product_budget import CurrentDevelopmentJournal
from .product_selection import MODEL_METHOD,VERSION,adapt,messages,output_schema,packet_from_form,resolve_proposal,SUMMARY_SCHEMA,summary_messages,attach_summary
from .product_runtime import LocalModel,validate_response,wait_for
from .v2_io import write_artifact
from .product_render import markdown_card,component_text
from .current_mentions import FIELD_LABELS,FALLBACKS,REASONS


class RequestStop:
    def __init__(self,event=None,root=PROJECT_ROOT):self.event=event or threading.Event();self.root=root
    def cancelled(self):return self.event.is_set() or (self.root/'STOP').exists() or os.environ.get('HORINGSKLAR_STOP')=='1'
    def check(self):require(not self.cancelled(),'stop_requested')


ERRORS={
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


def card_html(packet,book,result,method,elapsed):
    esc=lambda x:html.escape(str(x),quote=True)
    evidence={c['id']:c for c in book['candidates']}
    selected=set()
    def links(ids,repeated=True):
        selected.update(ids)
        if not ids:return ''
        link=lambda i:'<a class="source-link" href="#'+esc(i)+'">Vis kilde</a>'
        if not repeated:return ' '.join(link(i) for i in ids)
        return link(ids[0])+('<details class="more-evidence"><summary>Flere kildepassasjer ('+str(len(ids)-1)+')</summary>'+ ' '.join(link(i) for i in ids[1:])+'</details>' if len(ids)>1 else '')
    def date_text(part):
        if part['value']:return esc(component_text(part,'date') if len(part['value'])==10 else part['value'])
        if 'missing_year' in part.get('reasons',[]):return 'År mangler i teksten'
        return 'Ikke oppgitt' if part['state']=='unspecified' else 'Uklart – må kontrolleres'
    def group(g):
        return '<span>'+date_text(g['date'])+'</span><small>'+('kl. '+date_text(g['time']) if g['time']['value'] else 'Klokkeslett ikke oppgitt' if g['time']['state']=='unspecified' else 'Uklart klokkeslett')+'</small>'+links(g['evidence'])
    def scalar(field,label):
        value=result[field]['label'] if field=='subject' else result[field]['value']
        absent='Ingen støttet emnekategori valgt' if field=='subject' else ('Ikke oppgitt' if result[field]['state']=='unspecified' else 'Uklart – må kontrolleres')
        return '<section class="fact"><h3>'+label+'</h3><p>'+esc(value or absent)+'</p>'+links(result[field]['evidence'])+'</section>'
    overview=result.get('overview',{})
    current_states=result.get('current_field_assessment',{}).get('states',{})
    narrative_warnings=result.get('overview_review',{}).get('warnings',[])
    def statements(field,fallback):
        rows=overview.get(field,[])
        return ''.join('<p>'+esc(row['text'])+'</p>'+links(row['evidence'],repeated=False)+''.join(
            '<p class="error">Kildekontroll nødvendig: '+esc(w['message'])+'</p>' for w in narrative_warnings if w['field']==field and w['index']==index)
            for index,row in enumerate(rows)) or '<p>'+fallback+'</p>'
    source=packet['sources'][0]
    source_link='<p><a href="'+esc(source['url'])+'" target="_blank" rel="noopener noreferrer">Åpne offisiell kilde og svarinstruksjoner</a></p>' if source.get('url') else ''
    r=['<article class="review-card"><div class="card-top"><span class="eyebrow">KONTROLLUTKAST</span><span class="badge">Menneskelig gjennomgang kreves</span></div>',
       '<h2>'+esc(packet['sources'][0]['locator'])+'</h2>',
       '<p class="muted">'+esc('Syntetisk eksempel' if packet['input_kind']=='SYNTHETIC' else 'Offisiell kunngjøring · bekreftet forhåndsvisning' if packet['input_kind']=='OFFICIAL_URL' else 'Reelt, bruker-gjennomgått utdrag')+f' · {elapsed:.1f} sekunder</p>',
       '<section><h3>Kort om høringen</h3>'+('<p class="helper">Kildeutdrag – modellomtale kunne ikke lages. Gyldige fakta er beholdt.</p>' if result.get('summary_status')=='source_excerpt' else '')+statements('summary','Ingen kort omtale er laget fra denne teksten.')+'</section>',
       '<p class="error">Delvis oversikt: omtalen har konkrete kildebegrensninger som må kontrolleres. Modellens opprinnelige tekst er beholdt.</p>' if narrative_warnings else '',
       '<section class="fact"><h3>Hva bes det om innspill til?</h3>'+statements('feedback_request',FALLBACKS['feedback_request'] if current_states.get('feedback_request')=='unresolved' else 'Ingen nærmere spørsmål er hentet ut. Se kunngjøringen for hva det bes om innspill til.')+source_link+'</section>',
       '<section class="deadline"><h3>Svarfrist</h3>'+group(result['deadline'])+'</section>',
       scalar('audience','Hvem inviteres til å svare?'),
       '<section class="fact"><h3>Hvordan gir du innspill?</h3>'+statements('submission','Se kilden for svarinstruksjoner; ingen leveringsmåte er utledet.')+source_link+'</section>',
       '<p class="helper">Oversikten gjelder kunngjøringssiden. Vedlegg er ikke analysert.</p>' if packet['input_kind']=='OFFICIAL_URL' else '',
       '<section class="fact"><h3>Møter og informasjon</h3>']
    roles={'meeting':'Møte','site_visit':'Befaring','webinar':'Webinar','publication':'Publisering'}
    if not result['events']:r.append('<p>Ingen entydig hendelsesdato valgt.</p>')
    for event in result['events']:r.append('<div class="event"><b>'+roles[event['role']]+'</b>'+group(event)+'</div>')
    r.append('</section><section class="fact"><h3>Deltakere på arrangement</h3>')
    if not result['event_audience']:r.append('<p>Ikke oppgitt.</p>')
    for attendee in result['event_audience']:r.append('<p>'+esc(attendee['wording'])+'</p>'+links([attendee['evidence']]))
    r.append('</section>')
    if result.get('individual_conversations') or current_states.get('individual_conversations')=='unresolved':
        content=''.join('<p>'+esc(x['text'])+'</p>'+links(x['evidence']) for x in result.get('individual_conversations',[]))
        r.append('<section class="fact"><h3>Individuelle samtaler</h3><p>'+('Kildens opplysninger og eventuelle vilkår følger nedenfor. Dette angir ikke deltakere på det offentlige møtet.' if content else FALLBACKS['individual_conversations'])+'</p>'+content+'</section>')
    if result.get('current_field_source_information'):
        r.append('<section class="fact"><h3>Modellvalgt kildeinformasjon – ikke brukt som aktuell forespørsel eller tilbud</h3>'+''.join(
            '<h4>'+esc(FIELD_LABELS[x['field']])+'</h4><p>'+esc(REASONS[x['reason']])+'</p><blockquote>'+esc(x['text'])+'</blockquote>'+links(x['evidence'])
            for x in result['current_field_source_information'])+'</section>')
    warnings=['Utkast. Kontroller opplysningene og støttesitatene før bruk.']
    if result['unassigned_dates']:warnings.append('Én eller flere datoer har uavklart rolle. Se kildeteksten.')
    if result['publication_dates']:
        r.append('<details><summary>Publiseringsdatoer</summary>')
        for event in result['publication_dates']:r.append('<div>'+group(event)+'</div>')
        r.append('</details>')
    r.append('<div class="warnings"><h3>Før du bruker kortet</h3><ul>'+''.join('<li>'+esc(w)+'</li>' for w in warnings)+'</ul></div>')
    if result.get('secondary_information'):r.append('<details><summary>Annen informasjon fra kilden</summary>'+''.join('<p>'+esc(x['text'])+'</p>'+links(x['evidence']) for x in result['secondary_information'])+'</details>')
    r.append('<details class="evidence"><summary>Kilde og detaljer · eksakte passasjer</summary>'+source_link+
             '<p>'+esc(source['publisher'])+' · '+esc(source['captured_on'])+'</p>'+scalar('case_reference','Saksreferanse')+scalar('subject','Foreløpig emnekategori')+
             '<p class="helper">'+esc(method)+'</p>')
    if packet['input_kind']=='OFFICIAL_URL':
        p=packet['provenance'];actor=p['privacy_confirmation']['actor']
        r.append('<p class="helper">Hentet '+esc(p['retrieved_at'])+' · '+
                 ('Agentens egen utviklingsgjennomgang av forhåndsvisningen.' if actor=='agent_development' else 'Brukerens personvernbekreftelse av forhåndsvisningen.')+'</p>')
    # Every selected fact links to an actual exact candidate quote/context.
    for ident in sorted(selected,key=lambda i:evidence[i]['start']):
        c=evidence[ident]
        r.append('<section id="'+esc(ident)+'" class="quote"><blockquote>'+esc(c['quote'])+'</blockquote><details><summary>Sammenheng i kilden</summary><pre>'+esc(c['context'])+'</pre></details></section>')
    r.append('</details><details><summary>Hele utdraget</summary><pre>'+esc(packet['sources'][0]['text'])+'</pre></details></article>')
    return ''.join(r)


class ProductService:
    def __init__(self,root=PROJECT_ROOT,model=None,development=False):
        self.root=root;self.model=model or LocalModel(root);self.development=development
        self.lock=threading.Lock();self.allowance=CurrentDevelopmentJournal(root)

    def completion(self,stage,chat,schema,validator,out,stop,progress,meta,run_id):
        out.mkdir(parents=True,exist_ok=True)
        item={'stage':stage,'status':'preparing','requests_sent':0,'requests_completed':0};meta.setdefault('stages',[]).append(item)
        intent=None;started=None
        try:
            write_artifact(out/'schema.json',schema);write_artifact(out/'messages.json',chat)
            request=wait_for(lambda:self.model.prepare(chat,schema,stop,out),120,stop,self.model.close)
            item['prompt_tokens']=len(request['prompt']);meta.update(prompt_tokens=len(request['prompt']),model=self.model.info)
            stop.check()
            if self.development:
                intent=self.allowance.intent(run_id,stage);write_artifact(out/'development-reservation.json',intent)
            write_artifact(out/'request-intent.json',{'stage':stage,'run_id':run_id,'origin':meta['origin'],'policy':'two-sequential-local-requests'})
            meta['model_calls']+=1;item.update(status='sent_or_unknown',requests_sent=None)
            started=time.monotonic();progress('Modellen velger fakta og kildetekst …' if stage=='facts' else 'Modellen skriver kort omtale fra valgt kildetekst …')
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
                write_artifact(out/'manifest.json',{p.relative_to(out).as_posix():sha(p.read_bytes()) for p in sorted(out.rglob('*')) if p.is_file() and p!=out/'manifest.json'})
            finally:self.lock.release()
        # Returning saved success only happens after all artifacts + manifest exist.
        progress('Kort og kildebelegg er lagret.' if meta['status']=='saved' else user_error(meta['failure_code']))
        return {'directory':str(out),'metadata':meta,'result':result,'card_html':card}

    def close(self):self.model.close()
