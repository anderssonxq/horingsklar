"""Standalone product exports. Historical v1/v2 renderers and saved bytes stay intact."""
from datetime import date
from urllib.parse import quote

from .render import safe
from .current_mentions import FIELD_LABELS,FALLBACKS,REASONS as CURRENT_REASONS

MONTHS=('januar','februar','mars','april','mai','juni','juli','august','september','oktober','november','desember')
REASONS={
    'missing_year':'År mangler i teksten',
    'invalid_date':'Datoen i teksten er ugyldig',
    'invalid_time':'Klokkeslettet i teksten er ugyldig',
    'conflicting_date':'Kilden gir motstridende datoer',
    'conflicting_time':'Kilden gir motstridende klokkeslett',
    'different_date_candidates':'Flere forskjellige datoer må avklares',
    'qualified_role':'Datoens betydning er forbeholden eller uklar',
    'unsupported_time_syntax':'Klokkeslettets skrivemåte må kontrolleres',
    'unsupported_time_precision':'Klokkeslettets presisjon må kontrolleres',
    'explicit_timezone_unsupported':'Oppgitt tidssone må kontrolleres',
}


def component_text(part,kind):
    if part['value'] is not None:
        if kind=='date':
            value=date.fromisoformat(part['value'])
            return f'{value.day}. {MONTHS[value.month-1]} {value.year}'
        return part['value']
    reasons=part.get('reasons',[])
    if reasons:return '; '.join(dict.fromkeys(REASONS.get(r,'Opplysningen er uklar og må kontrolleres') for r in reasons))
    label='Dato' if kind=='date' else 'Klokkeslett'
    return label+' ikke oppgitt' if part['state']=='unspecified' else label+' er uklart – må kontrolleres'


def markdown_card(packet,book,result,metadata=None):
    """All selected facts link to included exact quotes; context is separate."""
    metadata=metadata or {}
    source=packet['sources'][0];candidates={c['id']:c for c in book['candidates']};selected=set()
    def links(ids,repeated=True):
        selected.update(ids)
        if not ids:return ''
        if not repeated:return ' '.join(f'[Kildebelegg](#{ident})' for ident in ids)
        primary=f'[Kildebelegg](#{ids[0]})'
        return primary+('\n\n<details><summary>Flere kildepassasjer ('+str(len(ids)-1)+')</summary>\n\n'+' '.join(f'[Kildebelegg](#{ident})' for ident in ids[1:])+'\n\n</details>\n' if len(ids)>1 else '')
    def group(value):
        day=component_text(value['date'],'date');time=component_text(value['time'],'time')
        if value['date']['value'] is not None:day='Dato: '+day
        if value['time']['value'] is not None:time='Klokkeslett: '+time
        return safe(day)+'. '+safe(time)+'. '+links(value['evidence'])
    status='Klart for menneskelig gjennomgang' if result['status']=='ready_for_review' else 'Opplysninger mangler eller er uklare – må gjennomgås'
    model=metadata.get('model',{}).get('model_name','Lokal modell')
    method=model+' · lokal modell' if result['model_calls'] else 'Deterministisk referanse · ingen modellkall'
    lines=['# Høringsklar – kontrollutkast','',f"## {safe(source['locator'])}",'',
           '**Syntetisk utviklingseksempel – ikke en virkelig høring.**' if packet['input_kind']=='SYNTHETIC' else '**Offisiell kunngjøring med bekreftet personvernforhåndsvisning; ingen menneskelig rettighetsgjennomgang er attestert.**' if packet['input_kind']=='OFFICIAL_URL' else '**Reelt, manuelt gjennomgått utdrag. Registrerte bekreftelser er ikke uavhengig verifisert.**','',
           '**Status:** '+status+'.','Metode: '+safe(method)+'.',
           'Alle opplysninger må kontrolleres av et menneske før bruk. Ingen automatisk publisering eller innsending.','']
    overview=result.get('overview',{})
    current_states=result.get('current_field_assessment',{}).get('states',{})
    for field,label,fallback in [('summary','Kort om høringen','Ingen kort omtale er laget fra denne teksten.'),
                                 ('feedback_request','Hva bes det om innspill til?','Ingen nærmere spørsmål er hentet ut. Se kunngjøringen for hva det bes om innspill til.'),
                                 ('submission','Hvordan gir du innspill?','Se kilden for svarinstruksjoner; ingen leveringsmåte er utledet.')]:
        lines+=['## '+label]
        if field=='summary' and result.get('summary_status')=='source_excerpt':
            lines+=['**Kildeutdrag – modellomtale kunne ikke lages. Gyldige fakta er beholdt.**']
        rows=overview.get(field,[])
        if not rows:lines+=[FALLBACKS[field] if current_states.get(field)=='unresolved' else fallback]
        for index,row in enumerate(rows):
            lines+=[safe(row['text'])+' '+links(row['evidence'],repeated=False)]
            for warning in result.get('overview_review',{}).get('warnings',[]):
                if warning['field']==field and warning['index']==index:lines+=['**Delvis oversikt – kildekontroll nødvendig:** '+safe(warning['message'])]
        if field=='submission' and source.get('url'):lines+=['Offisielle svarinstruksjoner: <'+quote(source['url'],safe=':/%?=&')+'>']
        lines+=['']
    if packet['input_kind']=='OFFICIAL_URL':
        lines+=['Oversikten gjelder kunngjøringssiden. Vedlegg er ikke analysert.','',
                'Hentet: '+safe(packet['provenance']['retrieved_at'])+'.',
                'Forhåndsvisningsbekreftelse: '+('agentens egen utviklingsgjennomgang' if packet['provenance']['privacy_confirmation']['actor']=='agent_development' else 'brukerens personvernbekreftelse')+'.','']
    lines+=['## Svarfrist',group(result['deadline']),'','## Møter og andre hendelser']
    roles={'meeting':'Møte','site_visit':'Befaring','webinar':'Webinar','publication':'Publisering'}
    lines += [f"- {roles[e['role']]}: {group(e)}" for e in result['events']] or ['Ingen hendelsesdato valgt.']
    if result['publication_dates']:
        lines+=['','## Publiseringsdatoer']+[group(e) for e in result['publication_dates']]
    lines+=['','## Hvem inviteres til å svare?',safe(result['audience']['value'] or ('Ikke oppgitt' if result['audience']['state']=='unspecified' else 'Uklart – må kontrolleres'))+' '+links(result['audience']['evidence']),
            '','## Deltakere på arrangement']
    lines += [safe(e['wording'])+' '+links([e['evidence']]) for e in result['event_audience']] or ['Ikke oppgitt.']
    if result.get('individual_conversations') or current_states.get('individual_conversations')=='unresolved':
        rows=result.get('individual_conversations',[])
        lines+=['','## Individuelle samtaler','Kildens opplysninger og eventuelle vilkår følger nedenfor. Dette angir ikke deltakere på det offentlige møtet.' if rows else FALLBACKS['individual_conversations']]
        lines += [safe(x['text'])+' '+links(x['evidence']) for x in rows]
    if result.get('current_field_source_information'):
        lines+=['','## Modellvalgt kildeinformasjon – ikke brukt som aktuell forespørsel eller tilbud','']
        for row in result['current_field_source_information']:
            lines+=['### '+FIELD_LABELS[row['field']],CURRENT_REASONS[row['reason']],safe(row['text'])+' '+links(row['evidence']),'']
    if result.get('secondary_information'):
        lines+=['','<details><summary>Annen informasjon fra kilden</summary>','']
        lines += [safe(x['text'])+' '+links(x['evidence']) for x in result['secondary_information']]
        lines+=['','</details>','']
    lines+=['','## Saksreferanse',safe(result['case_reference']['value'] or ('Ikke oppgitt' if result['case_reference']['state']=='unspecified' else 'Uklart – må kontrolleres'))+' '+links(result['case_reference']['evidence']),
            '','## Emnekategori',safe(result['subject']['label'] or 'Ingen støttet emnekategori valgt')+' '+links(result['subject']['evidence']),
            'Emnekatalogen er foreløpig og krever menneskelig gjennomgang.','','## Før du bruker kortet',
            '- Kontroller frist, målgruppe og alle kildebelegg mot kilden.',
            '- Kildehenvisninger gir sporbarhet, ikke bevis for at modellens omskriving er riktig.',
            '- Manglende år og klokkeslett er ikke fylt inn. En valgt datorolle betyr ikke at datoen er fullstendig avklart.']
    if result['unassigned_dates']:
        lines+=['- Datoer med uavklart rolle: '+str(len(result['unassigned_dates']))+'. '+links(result['unassigned_dates'])]
    for row in result['temporal_dispositions']:
        if row['role']=='excluded':lines+=['- En dato er utelatt fra frist og hendelser og må kontrolleres mot kilden. '+links([row['id']])]
    lines+=['','## Kilde og kontrollgrunnlag','Utgiver: '+safe(source['publisher'])+'.',
            'Kildelokator: '+safe(source['locator'])+'.','Utdrag klargjort/hentet: '+safe(source['captured_on'])+'.']
    if source.get('url'):
        # Admitted official source URLs only; this is a link, never a fetch.
        lines+=['Offentlig kilde: <'+quote(source['url'],safe=':/%?=&')+'>']
    lines+=['Referanseklokke for analysen: '+safe(result['reference_clock'])+' (vist med tidssone).',
            'Kildetekstens SHA-256: `'+source['text_sha256']+'`.',
            'Kildebelegg følger nedenfor. Strukturert resultat og øvrige data kan lastes ned separat som JSON.','','## Eksakte støttesitater']
    if not selected:lines+=['Ingen kildepassasje valgt som støtte for opplysningene over.']
    contexts={}
    for ident in sorted(selected,key=lambda i:candidates[i]['start']):
        c=candidates[ident]
        lines+=['',f'<a id="{ident}"></a>','',f"### Kildebelegg · tegn {c['start']}–{c['end']}",
                'Tegnintervall i utdraget: start inkludert, slutt ikke inkludert.','','**Eksakt støttesitat:**','']
        lines+=['> '+safe(line) for line in c['quote'].splitlines()]
        if c['context']!=c['quote']:
            context=contexts.setdefault(c['context'],len(contexts)+1)
            lines+=['',f'Videre sammenheng: [Kontekst {context}](#kontekst-{context}).']
    if contexts:
        lines+=['','## Videre sammenheng i kilden',
                'Dette er kontekst rundt støttesitatene, ikke det eksakte sitatet for hvert enkelt felt. Felles kontekst er vist én gang.']
        for text,number in contexts.items():
            lines+=['',f'<a id="kontekst-{number}"></a>','',f'### Kontekst {number}','']
            lines+=['> '+safe(line) for line in text.splitlines()]
    return '\n'.join(line.rstrip() for line in lines)+'\n'
