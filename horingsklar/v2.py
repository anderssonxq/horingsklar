"""Opt-in interpretation contract; no inference or source execution."""
import copy
import re
from datetime import date, time

from .admission import require
from .annotations import binding
from .catalogue import CATALOGUE
from .common import canonical, sha, MAX_ARTIFACT_BYTES
from .evidence import build_ledger as build_v1, DATE_RE, MONTHS
from .resolve import calendar
from .render import safe

METHODS = ('deterministic-v2-1', 'supplied-synthetic-v2')
ROLES = ('deadline','meeting','site_visit','webinar','publication','unresolved','excluded')


def component(state, value=None, reason=None):
    return {'state':state,'value':value,'reasons':[reason] if reason else []}


def parts(quote):
    m = DATE_RE.fullmatch(quote)
    require(m is not None, 'v2_date_span_invalid')
    try:
        if m['iso']:
            d = date.fromisoformat(m['iso'])
        else:
            y = m['year'] or m['nyear']
            if y is None:
                raise LookupError()
            month = MONTHS[m['month'].lower()] if m['month'] else int(m['nmonth'])
            d = date(int(y),month,int(m['day'] or m['nday']))
        dc = component('known', d.isoformat())
    except LookupError:
        dc = component('unclear', reason='missing_year')
    except ValueError:
        dc = component('unclear', reason='invalid_date')
    tc = component('unspecified')
    if m['hour'] is not None:
        try:
            tc = component('known',time(int(m['hour']),int(m['minute'])).isoformat(timespec='minutes'))
        except ValueError:
            tc = component('unclear',reason='invalid_time')
    word = re.split(r',?\s+(?:kl\.?|klokken)\s*',quote,flags=re.I)[0]
    return {'date':dc,'time':tc,'date_wording':word}


def ledger(packet, clock):
    base = build_v1(packet)
    source = packet['sources'][0]
    text = source['text']
    candidates = []
    def add(c):
        require(len(candidates)<128,'v2_candidate_overflow')
        candidates.append(c)
    for old in base['candidates']:
        if old['kind']=='audience':
            continue
        c = copy.deepcopy(old)
        c['hint'] = c.pop('role')
        if c['kind']=='date':
            c['value'] = parts(c['quote'])
            # A v1 invalid component is handled independently, not as role doubt.
            if c['problem'] in ('missing_year','invalid_date_or_time'):
                c['problem'] = None
            if c['problem'] in ('unsupported_time_syntax','unsupported_time_precision','explicit_timezone_unsupported'):
                c['value']['time'] = component('unclear',reason=c['problem'])
        add(c)
    spans = {}
    passage_problems = {}
    offset = 0
    paragraph_start = None
    paragraphs = []
    for line in text.splitlines(keepends=True):
        end = offset+len(line.rstrip('\n'))
        if line.strip():
            if paragraph_start is None:
                paragraph_start = offset
            spans[(offset,end)] = None
        elif paragraph_start is not None:
            paragraphs.append((paragraph_start,offset-1))
            paragraph_start = None
        offset += len(line)
    if paragraph_start is not None:
        paragraphs.append((paragraph_start,len(text.rstrip('\n'))))
    for lo,hi in paragraphs:
        spans[(lo,hi)] = None
    from .audience_evidence import role_scoped_spans
    for lo,hi in role_scoped_spans(text):spans.setdefault((lo,hi),None)
    for c in base['candidates']:
        if c['kind']=='audience':
            spans[(c['start'],c['end'])] = c['role']
            passage_problems[(c['start'],c['end'])] = c['problem']
    for (lo,hi),hint in sorted(spans.items()):
        ctx = next((p for p in paragraphs if p[0]<=lo and hi<=p[1]),(lo,hi))
        ident = {'source_id':source['source_id'],'source_sha256':source['text_sha256'],'kind':'passage','start':lo,'end':hi}
        add({**ident,'id':'ev-'+sha(canonical(ident))[:24], 'quote':text[lo:hi],
             'context_start':ctx[0],'context_end':ctx[1],'context':text[ctx[0]:ctx[1]],
             'value':text[lo:hi],'hint':hint,'problem':passage_problems.get((lo,hi))})
    book = {'schema_version':2,'input_kind':packet['input_kind'],'binding':binding(packet,clock),'candidates':candidates,
            'offset_unit':'unicode_code_point','interval':'half_open'}
    require(len(canonical(book))<=MAX_ARTIFACT_BYTES,'v2_ledger_byte_overflow')
    return book


def baseline(book):
    cs = book['candidates']
    def ids(kind,hint):
        return [c['id'] for c in cs if c['kind']==kind and c['hint']==hint]
    subjects = [c for c in cs if c['kind']=='subject']
    cats = {v for c in subjects for v in c['value']}
    return {'schema_version':2,'method':METHODS[0],'binding':book['binding'],
            'temporal':[{'id':c['id'],'role':c['hint'] if c['hint'] in ROLES[:-2] else 'unresolved','reason':None} for c in cs if c['kind']=='date'],
            'audience':ids('passage','consultation') if len(ids('passage','consultation'))==1 and not ids('passage','mixed') else [],
            'event_audience':ids('passage','event'), 'case_reference':ids('reference','current') if len(ids('reference','current'))==1 else [],
            'subject':{'id':subjects[0]['id'],'category':next(iter(cats))} if len(cats)==1 else None}


def validate_proposal(book, proposal, *, version=2, methods=METHODS):
    require(isinstance(proposal,dict) and set(proposal)=={'schema_version','method','binding','temporal','audience','event_audience','case_reference','subject'},'v2_proposal_fields')
    require(type(proposal['schema_version']) is int and proposal['schema_version']==version,'v2_proposal_version')
    require(proposal['method'] in methods and proposal['binding']==book['binding'],'v2_proposal_binding_or_method')
    byid = {c['id']:c for c in book['candidates']}
    rows = proposal['temporal']
    require(isinstance(rows,list) and len(rows)<=128,'v2_temporal_list')
    seen = []
    for row in rows:
        require(isinstance(row,dict) and set(row)=={'id','role','reason'},'v2_temporal_fields')
        require(isinstance(row['id'],str) and row['id'] in byid and byid[row['id']]['kind']=='date','v2_wrong_temporal_id')
        require(row['role'] in ROLES,'v2_unknown_role')
        c = byid[row['id']]
        if row['role']=='excluded':
            invalid = any(reason in ('invalid_date','invalid_time') for part in ('date','time') for reason in c['value'][part]['reasons'])
            require(row['reason']=='qualified_or_invalid' and (c['problem']=='qualified_date' or invalid),'v2_unsupported_exclusion')
        else:
            require(row['reason'] is None,'v2_unexpected_reason')
        seen.append(row['id'])
    require(len(set(seen))==len(seen) and set(seen)=={c['id'] for c in byid.values() if c['kind']=='date'},'v2_temporal_coverage')
    for field,kind,maximum in [('audience','passage',1),('event_audience','passage',128),('case_reference','reference',1)]:
        values = proposal[field]
        require(isinstance(values,list) and len(values)<=maximum and all(isinstance(i,str) for i in values),'v2_selection_shape')
        require(len(set(values))==len(values) and all(i in byid and byid[i]['kind']==kind for i in values),'v2_selection_id')
    require(not set(proposal['audience']) & set(proposal['event_audience']),'v2_conflicting_audience_roles')
    topic = proposal['subject']
    if topic is not None:
        require(isinstance(topic,dict) and set(topic)=={'id','category'} and isinstance(topic['id'],str),'v2_subject_fields')
        require(topic['id'] in byid and byid[topic['id']]['kind']=='subject' and topic['category'] in byid[topic['id']]['value'],'v2_subject_evidence')


def group(cs,clock,current=False):
    ids = [c['id'] for c in cs]
    def consensus(part):
        if not cs:
            return component('unspecified')
        values = [c['value'][part] for c in cs]
        if all(v==values[0] for v in values):
            return copy.deepcopy(values[0])
        return component('unclear',reason='conflicting_'+part)
    dc,tc = consensus('date'),consensus('time')
    identities = {c['value']['date']['value'] or c['value']['date_wording'] for c in cs}
    if len(identities)>1:
        tc = component('unclear',reason='different_date_candidates')
    if any(c['problem']=='qualified_date' for c in cs):
        dc,tc = component('unclear',reason='qualified_role'),component('unclear',reason='qualified_role')
    calc = {'status':'unknown_date','days':None,'instant':None}
    if dc['state']=='known':
        calc = calendar({'date':dc['value'],'time':tc['value'] if tc['state']=='known' else None,'problem':None},clock)
        if tc['state']=='unclear':
            calc['status']='unknown_time'
    return {'date':dc,'time':tc,'calendar':calc,'evidence':ids}


def resolve(book,proposal,clock, *, version=2, methods=METHODS, model_calls=0):
    validate_proposal(book,proposal,version=version,methods=methods)
    cs = {c['id']:c for c in book['candidates']}
    def selected(role):
        return [cs[r['id']] for r in proposal['temporal'] if r['role']==role]
    deadline = group(selected('deadline'),clock,True)
    def scalar(field):
        ids=proposal[field]
        unclear=bool(ids and cs[ids[0]]['problem'])
        return {'state':'unclear' if unclear else 'known' if ids else 'unspecified','value':cs[ids[0]]['value'] if ids and not unclear else None,'evidence':ids}
    audience,ref = scalar('audience'),scalar('case_reference')
    topic=proposal['subject']
    subject={'state':'known' if topic else 'unspecified','value':topic['category'] if topic else None,
             'label':CATALOGUE['categories'][topic['category']]['label'] if topic else None,'evidence':[topic['id']] if topic else []}
    unassigned=[r['id'] for r in proposal['temporal'] if r['role']=='unresolved']
    events=[{'role':r['role'],**group([cs[r['id']]],clock)} for r in proposal['temporal'] if r['role'] in ('meeting','site_visit','webinar')]
    publication=[{'role':'publication',**group([cs[r['id']]],clock)} for r in proposal['temporal'] if r['role']=='publication']
    ready=deadline['date']['state']=='known' and deadline['time']['state']!='unclear' and all(v['state']=='known' for v in (audience,ref,subject)) and not unassigned and deadline['calendar']['status']!='ambiguous_or_nonexistent_local_time' and all(e['date']['state']=='known' and e['time']['state']!='unclear' and e['calendar']['status']!='ambiguous_or_nonexistent_local_time' for e in events)
    return {'schema_version':version,'method':proposal['method'],'binding':book['binding'],
            'packet_id':book['binding']['packet_id'],'input_kind':book['input_kind'],'reference_clock':clock.isoformat(),
            'status':'ready_for_review' if ready else 'needs_review','draft_only':True,'model_calls':model_calls,'semantic_correctness_proven':False,
            'deadline':deadline,'events':events,'publication_dates':publication,
            'audience':audience,'case_reference':ref,'subject':subject,
            'event_audience':[{'evidence':i,'wording':cs[i]['value']} for i in proposal['event_audience']],
            'unassigned_dates':unassigned,'temporal_dispositions':proposal['temporal']}


def render(packet,book,result, *, artifact_links=None):
    states={'known':'Oppgitt','unspecified':'Ikke oppgitt','unclear':'Uklart'}
    roles={'meeting':'Møte','site_visit':'Befaring','webinar':'Webinar','publication':'Publisering'}
    calendars={'future':'Fremtidig tidspunkt','past':'Tidspunkt passert','future_date':'Fremtidig dato','past_date':'Dato passert','same_date_time_unspecified':'Samme dato; tidspunkt ikke oppgitt','at_reference_time':'Lik referanseklokken','unknown_date':'Ukjent dato','unknown_time':'Uklart klokkeslett','ambiguous_or_nonexistent_local_time':'Uavklart tidspunkt ved sommertidsskifte'}
    def links(ids):
        return ' '.join(f'[{i}](#{i})' for i in ids)
    def temporal_text(g):
        reasons=g['date']['reasons']+g['time']['reasons']
        return f"Dato: {g['date']['value'] or states[g['date']['state']]}; tid: {g['time']['value'] or states[g['time']['state']]}; kalender: {calendars.get(g['calendar']['status'],'Ukjent')}; kalenderdager: {g['calendar']['days'] if g['calendar']['days'] is not None else 'ukjent'}; tidspunkt: {g['calendar']['instant'] or 'ukjent'}. " + ('Årsak: '+', '.join(reasons)+'. ' if reasons else '') + links(g['evidence'])
    lines=['# Høringsklar v2 – kontrollutkast','',f"**{packet['input_kind']} · {result['status']}**",f"Metode: `{result['method']}`. Modellkall: {result['model_calls']}. Menneskelig kontroll kreves.",'','## Svarfrist',temporal_text(result['deadline']),'','## Hendelser']
    for g in result['events']+result['publication_dates']:
        lines.append('- '+roles[g['role']]+': '+temporal_text(g))
    lines+=['','## Målgruppe for høringen',safe(result['audience']['value'] or states[result['audience']['state']])+' '+links(result['audience']['evidence']),'','## Saksreferanse',safe(result['case_reference']['value'] or 'Ikke oppgitt')+' '+links(result['case_reference']['evidence']),'','## Emne',safe(result['subject']['label'] or 'Ikke oppgitt')+' '+links(result['subject']['evidence']),'Katalog: menneskelig gjennomgang gjenstår.']
    lines+=['','## Deltakere på arrangement']+[safe(e['wording'])+' '+links([e['evidence']]) for e in result['event_audience']]
    artifacts=artifact_links if artifact_links is not None else '[Pakke](packet.json) · [Evidens](ledger.json) · [Forslag](decision.json) · [Resultat](result.json) · [Metadata](metadata.json)'
    lines+=['','## Kontrollgrunnlag',f"Referanseklokke: {result['reference_clock']}. Europe/Oslo.",f"Pakkehash: {book['binding']['packet_sha256']}",f"Uavklarte datoer: {len(result['unassigned_dates'])}.",'Mekanisk samsvar beviser ikke semantisk riktighet. Ingen automatisk publisering.','', artifacts,'', '## Eksakte kildepassasjer']
    source=packet['sources'][0]
    lines += [safe('Utgiver: '+source['publisher']+'; lokator: '+source['locator']+'; opprettet/hentet: '+source['captured_on']), 'Kildetekstens SHA-256: `'+source['text_sha256']+'`']
    for c in book['candidates']:
        lines += ['',f"<a id=\"{c['id']}\"></a>",'',f"**{c['id']}** [{c['start']}, {c['end']}) · {c['kind']} · signal: {c['hint'] or 'uavklart'}",'']
        lines += ['> '+safe(line) for line in c['context'].splitlines()]
    return '\n'.join(lines)+'\n'
