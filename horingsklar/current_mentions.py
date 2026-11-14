"""Bounded assessment of model-selected requests/offers, not a language parser."""
import re

POLICY='current-mentions-1'
FEEDBACK=r'(?:innspill|merknader|høringssvar|uttalelser|synspunkter)'
BOOK=r'(?:reservere|bestille|avtale|booke)'
TALK=r'(?:samtale(?:r|n)?|veiledning|møtetid)'
BREAK=re.compile(r'[;!?\n]|\.(?=\s+[A-ZÆØÅ]|\s*$)|,\s*|\b(?:og|men)\s+(?=(?:vi\s+)?(?:ber|inviterer|ønsker|mottok|kan|tilbyr|har)\b)')
FUTURE=r'\b(?:vedtas|godkjennes)\b|\bblir\s+(?:vedtatt|godkjent|innført|mulig|aktuelt)\b'
FIELD_LABELS={'feedback_request':'Innspill','individual_conversations':'Individuelle samtaler'}
FALLBACKS={'feedback_request':'Ikke avklart som en aktuell forespørsel om innspill. Se kildeinformasjonen nedenfor.',
           'individual_conversations':'Ikke avklart som et aktuelt tilbud om samtale. Se kildeinformasjonen nedenfor.'}
REASONS={
    'explicit_current_request':'Passasjen inneholder en uttrykkelig aktuell forespørsel.',
    'explicit_current_offer':'Passasjen inneholder et uttrykkelig aktuelt tilbud; vilkårene er beholdt.',
    'historical_receipt':'Passasjen omtaler tidligere mottatte innspill.',
    'historical_request_or_offer':'Forespørselen eller muligheten er uttrykkelig omtalt i fortid.',
    'explicitly_unavailable':'Passasjen sier uttrykkelig at bestilling ikke er mulig eller er stengt.',
    'negated_request':'Passasjen avviser uttrykkelig forespørselen om innspill.',
    'hypothetical':'Forespørselen eller tilbudet er bare hypotetisk eller avhenger av et fremtidig vedtak.',
    'descriptive_or_reported':'Formuleringen beskriver eller refererer en ytring uten å avklare en aktuell forespørsel eller et tilbud.',
    'condition_unresolved':'Kontrollen kan ikke avklare om vilkåret beskriver et aktuelt tilbud eller bare en fremtidig mulighet.',
    'conflicting_clauses':'Passasjen har motstridende opplysninger om aktuell tilgjengelighet.',
    'wording_unresolved':'Denne avgrensede kontrollen kan ikke avklare en aktuell forespørsel eller et tilbud.'}


def segments(text):
    start=0
    for m in [*BREAK.finditer(text),None]:
        end=m.start() if m else len(text)
        a=start+len(text[start:end])-len(text[start:end].lstrip());b=end-len(text[start:end])+len(text[start:end].rstrip())
        if a<b:yield a,b,text[a:b]
        start=m.end() if m else len(text)


def assess(candidate,field):
    quote=candidate['quote'];context=candidate['context'];offset=candidate['start']-candidate['context_start']
    if offset<0 or context[offset:offset+len(quote)]!=quote:
        context=quote;offset=0;base=candidate['start']
    else:base=candidate['context_start']
    spans=list(segments(context));clauses=[]
    for index,(a,b,text) in enumerate(spans):
        if b<=offset or a>=offset+len(quote):continue
        target=FEEDBACK if field=='feedback_request' else TALK
        if not re.search(r'\b'+target+r'\b',text,re.I):continue
        has=lambda pattern:re.search(pattern,text,re.I)
        conditions=[text] if re.match(r'(?:hvis|dersom|om)\b',text,re.I) else []
        for neighbour in (index-1,index+1):
            if 0<=neighbour<len(spans):
                x,y,other=spans[neighbour];separator=context[min(b,y):max(a,x)]
                if ',' in separator and '.' not in separator and re.match(r'(?:hvis|dersom|om)\b',other,re.I):conditions.append(other)
        hypothetical=any(re.search(FUTURE,c,re.I) for c in conditions)
        unknown_condition=any(not re.search(FUTURE,c,re.I) and not (re.search(r'\b(?:du|dere)\b',c,re.I)
            and re.search(r'\b(?:delta|møte|ønsker|trenger|behov|berørt|interessert|forhindret)\b',c,re.I)) for c in conditions)
        reported=has(r'\b(?:beskriver|omtaler|illustrerer|forklarer)\b|\b(?:sa|opplyste)\s+at\b')
        decision='unresolved';reason='wording_unresolved';positive=None
        if field=='feedback_request':
            positive=has(r'\b(?:ber|inviterer)\b.{0,100}?\b(?:om|til)\s+(?:skriftlige\s+)?'+FEEDBACK+r'\b|\bønsker\s+(?:nå\s+)?(?:skriftlige\s+)?'+FEEDBACK+r'\b')
            deadline=has(r'\bfrist(?:en)?\s+for\s+(?:(?:å\s+)?(?:komme\s+med|gi|sende|levere)\s+)?'+FEEDBACK+r'(?:\s+og\s+'+FEEDBACK+r')?\s+(?:til|om|på)\b')
            historical=has(r'\b(?:mottok|mottatt|fikk|tok\s+imot|kom\s+inn)\b.{0,70}\b'+FEEDBACK+r'\b|\b'+FEEDBACK+r'\b.{0,50}\bble\s+mottatt\b')
            past_request=has(r'\b(?:ba|ønsket|inviterte)\b.{0,80}\b'+FEEDBACK+r'\b') or (deadline and has(r'\b(?:var|utløp|gikk\s+ut)\b'))
            negative=has(r'\b(?:ber|ønsker|inviterer)\s+(?:nå\s+)?(?:ikke|aldri)\b')
            hypothetical=hypothetical or bool(has(r'\b(?:ville|kunne|skulle)\s+(?:vi\s+)?(?:be|invitere|ønske)\b'))
            if negative:decision,reason='withhold','negated_request'
            elif hypothetical:decision,reason='withhold','hypothetical'
            elif reported and (not (positive or deadline) or reported.start()<(positive or deadline).start()):reason='descriptive_or_reported'
            elif unknown_condition:reason='condition_unresolved'
            elif positive:decision,reason='retain','explicit_current_request'
            elif past_request:decision,reason='withhold','historical_request_or_offer'
            elif deadline:positive=deadline;decision,reason='retain','explicit_current_request'
            elif historical:decision,reason='withhold','historical_receipt'
        else:
            unavailable=has(r'\b(?:er|blir)\s+(?:det\s+)?ikke\s+(?:lenger\s+)?(?:mulig|anledning|adgang|tilgjengelig)\b.{0,60}\b'+BOOK+r'\b|\bkan\s+(?:(?:du|dere|man|vi)\s+)?ikke\s+(?:lenger\s+)?'+BOOK+r'\b|\b(?:bestilling|reservasjon|booking)\b.{0,60}\ber\s+stengt\b')
            positive=has(r'\bkan\s+(?:(?:du|dere|man|vi)\s+)?(?:(?:også|nå)\s+)?'+BOOK+r'\b|\bkan\s+(?:(?:også|nå)\s+)?(?:reserveres|bestilles|avtales|bookes)\b|\ber\s+(?:det\s+)?mulig\s+å\s+'+BOOK+r'\b')
            historical=has(r'\bvar\s+(?:det\s+)?mulig\s+å\s+'+BOOK+r'\b') or (has(r'\b(?:tidligere|i\s+fjor|forrige)\b') and has(r'\bkunne\b.{0,40}\b'+BOOK+r'\b'))
            hypothetical=hypothetical or bool(has(r'\b(?:ville|skulle)\s+(?:kunne\s+)?'+BOOK+r'\b'))
            if unavailable:decision,reason='withhold','explicitly_unavailable'
            elif hypothetical:decision,reason='withhold','hypothetical'
            elif reported and (not positive or reported.start()<positive.start()):reason='descriptive_or_reported'
            elif unknown_condition:reason='condition_unresolved'
            elif historical:decision,reason='withhold','historical_request_or_offer'
            elif positive:decision,reason='retain','explicit_current_offer'
        # Context can disqualify a fragment, but cannot supply its missing positive wording.
        if decision=='retain' and not (offset<=a+positive.start() and a+positive.end()<=offset+len(quote)):
            decision,reason='unresolved','wording_unresolved'
        clauses.append({'text':text,'start':base+a,'end':base+b,'decision':decision,'reason':reason})
    retained=any(c['decision']=='retain' for c in clauses)
    conflict=retained and any(c['reason'] in ('explicitly_unavailable','negated_request') for c in clauses)
    if conflict:decision,reason='unresolved','conflicting_clauses'
    elif retained:decision,reason='retain','explicit_current_request' if field=='feedback_request' else 'explicit_current_offer'
    elif clauses and all(c['decision']=='withhold' for c in clauses):decision,reason='withhold',clauses[0]['reason']
    else:decision,reason='unresolved',next((c['reason'] for c in clauses if c['decision']=='unresolved'),'wording_unresolved')
    return {'field':field,'evidence':[candidate['id']],'text':quote,'context':candidate['context'],
            'start':candidate['start'],'end':candidate['end'],'decision':decision,'reason':reason,'clauses':clauses}


def apply_assessment(book,proposal,result):
    candidates={c['id']:c for c in book['candidates']};decisions=[];source_info=[];states={}
    for field,key in [('feedback_request','feedback_passages'),('individual_conversations','conversation_passages')]:
        rows=[]
        for ident in proposal[key]:
            c=candidates[ident];decision=assess(c,field);decisions.append(decision)
            row={'text':c['quote'],'basis':c['quote'],'evidence':[ident],'kind':'source_excerpt'}
            if decision['decision']=='retain':rows.append(row)
            else:source_info.append({**row,'field':field,'decision':decision['decision'],'reason':decision['reason']})
        states[field]='supported' if rows else 'unresolved' if proposal[key] else 'not_extracted'
        if field=='feedback_request':result['overview'][field]=rows
        else:result[field]=rows
    result['current_field_assessment']={'policy':POLICY,'derived_from':'unchanged_model_proposal',
        'model_accuracy_proven':False,'states':states,'decisions':decisions}
    result['current_field_source_information']=source_info
    if source_info:result['status']='needs_review'
