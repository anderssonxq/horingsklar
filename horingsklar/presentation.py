"""Shared notice-card presentation. Derived view data never changes saved results."""
import html
import json
from datetime import datetime
from urllib.parse import quote as uri_quote
from .product_render import component_text
from .presentation_time import display_clock,relative,next_event,ROLES
from .calendar_export import entries,calendar_start
from .current_mentions import FIELD_LABELS,REASONS
from .render import safe

SCOPE='Basert på kunngjøringen. Vedlegg er ikke analysert.'
DRAFT='Utkast – kontroller opplysningene mot kilden før bruk.'

def source_ids(result):
    ids=set()
    for key in ('deadline','audience','case_reference','subject'):ids.update(result[key]['evidence'])
    for key in ('events','publication_dates'):
        for row in result[key]:ids.update(row['evidence'])
    ids.update(row['evidence'] for row in result['event_audience'])
    ids.update(result['unassigned_dates'])
    for rows in result.get('overview',{}).values():
        for row in rows:ids.update(row['evidence'])
    for key in ('individual_conversations','secondary_information','current_field_source_information'):
        for row in result.get(key,[]):ids.update(row['evidence'])
    ids.update(result.get('summary_sources',[]))
    ids.update(row['id'] for row in result['temporal_dispositions'] if row['role']=='excluded')
    return ids

def gaps(result):
    missing=[];unclear=[];overview=result.get('overview',{});states=result.get('current_field_assessment',{}).get('states',{})
    def add(label,state,ids=()):
        # Empty extraction has no positive claim to cite; uncertain wording keeps its evidence.
        (missing if state=='unspecified' else unclear).append((label,[] if state=='unspecified' else list(ids)))
    for part,label in [('date','dato for svarfrist'),('time','klokkeslett for svarfrist')]:
        c=result['deadline'][part]
        if c['value'] is None:add(label+(' (år mangler)' if 'missing_year' in c.get('reasons',[]) else ''),c['state'],result['deadline']['evidence'])
    if not overview.get('summary'):missing.append(('sammendrag',[]))
    for field,label in [('feedback_request','tema for innspill'),('individual_conversations','tilbud om individuelle samtaler')]:
        rows=overview.get(field,[]) if field=='feedback_request' else result.get(field,[])
        if not rows and states.get(field)=='unresolved':
            ids=[i for row in result.get('current_field_source_information',[]) if row['field']==field for i in row['evidence']]
            unclear.append((label,ids))
        elif not rows and field=='feedback_request':missing.append((label,[]))
    if not overview.get('submission'):missing.append(('svarinstruksjoner',[]))
    for key,label in [('audience','hvem som inviteres til å svare'),('case_reference','saksreferanse')]:
        if result[key]['value'] is None:add(label,result[key]['state'],result[key]['evidence'])
    if result['events'] and not result['event_audience']:missing.append(('møtedeltakere',[]))
    if result['unassigned_dates']:unclear.append(('betydningen av noen datoer',result['unassigned_dates']))
    for group,label in [(result['deadline'],'tidspunktet for svarfristen'),*[(e,'tidspunktet for en hendelse') for e in result['events']]]:
        if group['date']['state']=='known' and group['time']['state']=='known' and calendar_start(group) is None:
            unclear.append((label+' i Europe/Oslo',group['evidence']))
    return missing,unclear

def view(packet,book,result,clock=None):
    now=display_clock(clock);cs={c['id']:c for c in book['candidates']};ids=source_ids(result)
    ordered=sorted(ids,key=lambda i:(cs[i]['start'],cs[i]['end'],i))
    return {'reference_clock':now.isoformat(),'timezone':'Europe/Oslo','next_event':next_event(result,now),
            'deadline_relative':relative(result['deadline'],now,True),'event_relatives':[relative(e,now) for e in result['events']],
            'saved_calendar_reference':'result.reference_clock',
            'sources':[{'number':n+1,'id':i} for n,i in enumerate(ordered)],
            'calendar_entries':[{'key':key,'label':label,'all_day':not hasattr(calendar_start(group),'hour')} for key,label,group in entries(result)]}

def summary_basis(result):
    return list(dict.fromkeys(result.get('summary_sources') or [i for r in result.get('overview',{}).get('summary',[]) for i in r['evidence']]))

def html_card(packet,book,result,method,elapsed,clock=None,metadata=None):
    esc=lambda v:html.escape(str(v),quote=True)
    data=view(packet,book,result,clock);now=display_clock(datetime.fromisoformat(data['reference_clock']))
    cs={c['id']:c for c in book['candidates']};numbers={r['id']:r['number'] for r in data['sources']};selected=source_ids(result)
    def refs(ids,repeated=False):
        ids=list(dict.fromkeys(ids))
        link=lambda i:'<a class="source-link" data-source="'+esc(i)+'" href="#'+esc(i)+'" aria-label="Vis sitat '+str(numbers[i])+'">['+str(numbers[i])+']</a>'
        if repeated and len(ids)>1:return link(ids[0])+'<details class="more-evidence"><summary>Flere kildepassasjer ('+str(len(ids)-1)+')</summary>'+''.join(link(i) for i in ids[1:])+'</details>'
        return ''.join(link(i) for i in sorted(ids,key=lambda i:numbers[i]))
    calendar={key:label for key,label,_ in entries(result)}
    def date_block(group,key=None,deadline=False):
        label=component_text(group['date'],'date');time=component_text(group['time'],'time')
        out='<p class="date-value">'+esc(label)+'</p><p>'+('kl. '+esc(time) if group['time']['value'] else esc(time))+'</p>'
        rel=relative(group,now,deadline)
        if rel:out+='<p class="relative">'+esc(rel)+'</p>'
        out+=refs(group['evidence'],repeated=True)
        if key in calendar:
            all_day=not hasattr(calendar_start(group),'hour')
            label='Last ned '+('frist' if deadline else 'hendelse')+' (.ics'+(' – heldagsmarkør' if all_day else '')+')'
            out+='<button type="button" class="secondary calendar-download" data-calendar="'+key+'" aria-label="'+esc(label+' '+component_text(group['date'],'date'))+'">'+esc(label)+'</button>'
        return out
    source=packet['sources'][0];overview=result.get('overview',{});meta=metadata or {}
    out=['<article class="review-card"><h2>'+esc(source['locator'])+'</h2>']
    if source.get('url'):out+=['<a class="official-source" href="'+esc(source['url'])+'" target="_blank" rel="noopener noreferrer">Åpne kunngjøringen</a>']
    out+=['<p class="draft">'+('Syntetisk eksempel. ' if packet['input_kind']=='SYNTHETIC' else '')+DRAFT+'</p>', '<p class="scope">'+SCOPE+'</p>']
    priority=''
    if result['deadline']['date']['state']!='unspecified':priority+='<section class="deadline"><h3>Svarfrist</h3>'+date_block(result['deadline'],'deadline',True)+'</section>'
    nxt=data['next_event']
    if nxt is not None:
        e=result['events'][nxt];priority+='<section class="next-event"><h3>Neste '+esc(ROLES[e['role']].lower())+'</h3>'+date_block(e,'event-'+str(nxt))+'</section>'
    if priority:out+=['<div class="date-priority">'+priority+'</div>']
    rows=overview.get('summary',[])
    if rows:
        out+=['<section class="proposal-summary"><h3>Kort om høringen</h3>']
        if result.get('summary_status')=='source_excerpt':out+=['<p>Kildeutdrag – modellomtale kunne ikke lages.</p>']
        out+=['<p>'+esc(r['text'])+'</p>' for r in rows]
        out+=['<p class="summary-basis">Kildegrunnlag for sammendraget '+refs(summary_basis(result))+'</p></section>']
    for field,label in [('submission','Hvordan gir du innspill?'),('feedback_request','Hva bes det om innspill til?')]:
        if overview.get(field):out+=['<section class="fact"><h3>'+label+'</h3>'+''.join('<p>'+esc(r['text'])+' '+refs(r['evidence'])+'</p>' for r in overview[field])+'</section>']
    for key,label in [('audience','Hvem inviteres til å svare?'),('case_reference','Saksreferanse')]:
        if result[key]['value']:out+=['<section class="fact"><h3>'+label+'</h3><div>'+esc(result[key]['value'])+' '+refs(result[key]['evidence'],repeated=True)+'</div></section>']
    for key,label in [('event_audience','Møtedeltakere'),('individual_conversations','Individuelle samtaler')]:
        if result.get(key):out+=['<section class="fact"><h3>'+label+'</h3>'+''.join('<p>'+esc(r.get('text',r.get('wording')))+' '+refs(r['evidence'] if isinstance(r['evidence'],list) else [r['evidence']])+'</p>' for r in result[key])+'</section>']
    missing,unclear=gaps(result)
    for rows,label in [(missing,'Ikke hentet ut fra kunngjøringen'),(unclear,'Må avklares')]:
        if rows:out+=['<p class="gap '+('unclear' if rows is unclear else '')+'"><strong>'+label+':</strong> '+ '; '.join(esc(text)+(' '+refs(ids) if ids else '') for text,ids in rows)+'.</p>']
    warnings=[w for w in result.get('overview_review',{}).get('warnings',[]) if w['code']!='summary_repeats_date']
    for w in warnings:out+=['<p class="specific-warning">Kildekontroll nødvendig: '+esc(w['message'])+'</p>']
    others=[(i,e) for i,e in enumerate(result['events']) if i!=nxt]
    if others or result['publication_dates']:
        out+=['<details><summary>Andre datoer og hendelser</summary>']
        for i,e in others:out+=['<section><h4>'+esc(ROLES.get(e['role'],'Hendelse'))+'</h4>'+date_block(e,'event-'+str(i))+'</section>']
        for e in result['publication_dates']:out+=['<section><h4>Publisering</h4>'+date_block(e)+'</section>']
        out+=['</details>']
    out+=['<details id="sources"><summary>Kilder og utdrag</summary><p>'+esc(source['publisher'])+'</p>']
    for row in result.get('current_field_source_information',[]):out+=['<p class="source-information"><strong>'+esc(FIELD_LABELS[row['field']])+':</strong> '+esc(REASONS[row['reason']])+' '+refs(row['evidence'])+'</p>']
    for row in result.get('secondary_information',[]):out+=['<p>'+esc(row['text'])+' '+refs(row['evidence'])+'</p>']
    for ident in sorted(selected,key=lambda i:numbers[i]):
        c=cs[ident];out+=['<section id="'+esc(ident)+'" class="quote" tabindex="-1"><h4>Kilde '+str(numbers[ident])+'</h4><blockquote>'+esc(c['quote'])+'</blockquote>']
        if c['context']!=c['quote']:out+=['<details><summary>Vis sammenheng</summary><pre>'+esc(c['context'])+'</pre></details>']
        out+=['<small>Tegn '+str(c['start'])+'–'+str(c['end'])+' · '+esc(ident)+'</small></section>']
    out+=['<details id="complete-excerpt"><summary>Hele den rensede teksten</summary><pre>'+esc(source['text'])+'</pre></details></details>',
          '<details id="analysis-method"><summary>Analysemetode</summary><p>'+esc(method)+' · '+f'{elapsed:.3f} sekunder'+'</p><p>Inntil to lokale modellforespørsler: opplysninger og sammendrag.</p>',
          '<p>Datooversikt beregnet '+esc(data['reference_clock'])+' (Europe/Oslo). Opprinnelig analyse: '+esc(result['reference_clock'])+'.</p>']
    if not result['subject']['label']:out+=['<p>Ingen støttet emnekategori valgt.</p>']
    else:out+=['<p>Foreløpig emnekategori: '+esc(result['subject']['label'])+' '+refs(result['subject']['evidence'])+'</p>']
    if packet['input_kind']=='OFFICIAL_URL':out+=['<p>Hentet '+esc(packet['provenance']['retrieved_at'])+'. Forhåndsvisningsbekreftelse: '+('agentens egen utviklingsgjennomgang' if packet['provenance']['privacy_confirmation']['actor']=='agent_development' else 'brukerens eksplisitte handling')+'.</p>']
    if meta:out+=['<details><summary>Teknisk sporbarhet</summary><pre>'+esc(json.dumps(meta,ensure_ascii=False,indent=2))+'</pre></details>']
    out+=['</details></article>'];return ''.join(out)

def markdown_card(packet,book,result,metadata=None,clock=None):
    data=view(packet,book,result,clock);now=display_clock(datetime.fromisoformat(data['reference_clock']))
    cs={c['id']:c for c in book['candidates']};numbers={r['id']:r['number'] for r in data['sources']};source=packet['sources'][0]
    def refs(ids,repeated=False):
        ids=list(dict.fromkeys(ids))
        link=lambda i:f'[{numbers[i]}](#{i})'
        if repeated and len(ids)>1:return link(ids[0])+'\n\n<details><summary>Flere kildepassasjer ('+str(len(ids)-1)+')</summary>\n\n'+' '.join(link(i) for i in ids[1:])+'\n\n</details>\n'
        return ' '.join(link(i) for i in sorted(ids,key=lambda i:numbers[i]))
    def group(g,deadline=False):return safe(component_text(g['date'],'date'))+' · '+safe(component_text(g['time'],'time'))+' · '+safe(relative(g,now,deadline))+' '+refs(g['evidence'],repeated=True)
    lines=['# '+safe(source['locator']),'']
    if source.get('url'):lines+=['[Åpne kunngjøringen](<'+uri_quote(source['url'],safe=':/%?=&')+'>)','']
    lines+=[('Syntetisk eksempel. ' if packet['input_kind']=='SYNTHETIC' else '')+DRAFT,'', '**'+SCOPE+'**','']
    if result['deadline']['date']['state']!='unspecified':lines+=['## Svarfrist',group(result['deadline'],True),'']
    nxt=data['next_event']
    if nxt is not None:
        e=result['events'][nxt];lines+=['## Neste '+ROLES[e['role']].lower(),group(e),'']
    overview=result.get('overview',{})
    if overview.get('summary'):
        lines+=['## Kort om høringen']
        if result.get('summary_status')=='source_excerpt':lines+=['Kildeutdrag – modellomtale kunne ikke lages.']
        lines += [safe(r['text']) for r in overview['summary']]
        lines += ['Kildegrunnlag for sammendraget '+refs(summary_basis(result)),'']
    for field,label in [('submission','Hvordan gir du innspill?'),('feedback_request','Hva bes det om innspill til?')]:
        if overview.get(field):lines+=['## '+label]+[safe(r['text'])+' '+refs(r['evidence']) for r in overview[field]]+['']
    for field,label in [('audience','Hvem inviteres til å svare?'),('case_reference','Saksreferanse')]:
        if result[field]['value']:lines+=['## '+label,safe(result[field]['value'])+' '+refs(result[field]['evidence'],repeated=True),'']
    for field,label in [('event_audience','Møtedeltakere'),('individual_conversations','Individuelle samtaler')]:
        if result.get(field):lines+=['## '+label]+[safe(r.get('text',r.get('wording')))+' '+refs(r['evidence'] if isinstance(r['evidence'],list) else [r['evidence']]) for r in result[field]]+['']
    for rows,label in zip(gaps(result),('Ikke hentet ut fra kunngjøringen','Må avklares')):
        if rows:lines+=['**'+label+':** '+'; '.join(safe(t)+(' '+refs(ids) if ids else '') for t,ids in rows)+'.','']
    for w in result.get('overview_review',{}).get('warnings',[]):
        if w['code']!='summary_repeats_date':lines+=['Kildekontroll nødvendig: '+safe(w['message']),'']
    other=[e for i,e in enumerate(result['events']) if i!=nxt]+result['publication_dates']
    if other:lines+=['## Andre datoer og hendelser']+[safe(ROLES.get(e.get('role'),'Publisering'))+': '+group(e) for e in other]+['']
    lines+=['## Kilder og utdrag','Utgiver: '+safe(source['publisher'])+'.','']
    for row in result.get('current_field_source_information',[]):lines += [FIELD_LABELS[row['field']]+': '+REASONS[row['reason']]+' '+refs(row['evidence']),'']
    for row in result.get('secondary_information',[]):lines += [safe(row['text'])+' '+refs(row['evidence']),'']
    for row in data['sources']:
        c=cs[row['id']];lines+=['<a id="'+row['id']+'"></a>','','### Kilde '+str(row['number']),'**Eksakt støttesitat:**','']
        lines += ['> '+safe(line) for line in c['quote'].splitlines()]
        if c['context']!=c['quote']:lines+=['','<details><summary>Sammenheng</summary>','']+['> '+safe(line) for line in c['context'].splitlines()]+['','</details>']
        lines+=['','Tegn '+str(c['start'])+'–'+str(c['end'])+' · `'+c['id']+'`.','']
    lines+=['<details><summary>Hele den rensede teksten</summary>','', '<pre>'+html.escape(source['text'])+'</pre>','','</details>','','## Analysemetode',
            safe((metadata or {}).get('model',{}).get('model_name','Lokal modell') if result['model_calls'] else 'Deterministisk referanse · ingen modellkall'),
            'Datooversikt beregnet '+safe(data['reference_clock'])+' (Europe/Oslo).',
            'Opprinnelig analyse: '+safe(result['reference_clock'])+'.',
            'Inntil to lokale forespørsler. Ingen modellkall ved visning eller eksport.']
    if metadata:
        if metadata.get('elapsed_seconds') is not None:lines+=['Analysetid: '+str(metadata['elapsed_seconds'])+' sekunder.']
        lines+=['','<details><summary>Teknisk sporbarhet</summary>','','<pre>'+html.escape(json.dumps(metadata,ensure_ascii=False,indent=2))+'</pre>','','</details>']
    if not result['subject']['label']:lines+=['Ingen støttet emnekategori valgt.']
    else:lines+=['Foreløpig emnekategori: '+safe(result['subject']['label'])+' '+refs(result['subject']['evidence'])]
    return '\n'.join(lines)+'\n'
