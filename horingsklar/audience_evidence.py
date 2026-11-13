"""Shared positive evidence eligibility, not a notice-specific audience answer."""
import re
from .evidence import DATE_RE,REFERENCE


def people(phrase):
    if re.match(r'\s*(?:ingen|ikke)\b',phrase,re.I):return False
    phrase=DATE_RE.sub('',phrase)
    phrase=REFERENCE.sub('',phrase)
    words=re.findall(r'[a-zæøå]{2,}',phrase.lower())
    return any(w not in {'kl','klokken','innspill','merknader','høringssvar','møte','webinar','befaring','er','og','til','for'} for w in words)


def eligible_audiences(book):
    eligible={'audience':set(),'event_audience':set()}
    consultation=[r'\b(?:høringsinstanser|målgruppe for høringen)\s*:\s*(.+)',
        r'\bhøringen\s+(?:er\s+)?(?:rettet mot|henvender seg til|åpen for)\s+(.+)',
        r'\b(?:ber|inviterer|oppfordrer)\s+(.+?)\s+(?:om|til)\s+(?:å\s+)?(?:gi\s+|sende\s+|levere\s+)?(?:skriftlige\s+)?(?:innspill|merknader|høringssvar|uttalelser)',
        r'(.+?)\s+(?:inviteres|oppfordres|bes)\s+(?:til å|om å|om)\s+(?:gi|sende|levere)\s+(?:skriftlige\s+)?(?:innspill|merknader|høringssvar|uttalelser)',
        r'\b(?:innspill|merknader|uttalelser)\s+(?:ønskes|bes)\s+fra\s+(.+)']
    event=[r'\b(?:folkemøtet|møtet|webinaret|befaringen|informasjonsmøtet)\s+(?:er\s+)?(?:åpent|åpen|rettet|forbeholdt)\s+(?:for|mot)\s+(.+)',
        r'\b(?:folkemøte|møte|webinar|befaring|informasjonsmøte)\s+for\s+(.+)',
        r'\b(?:inviterer|invitasjon til)\s+(.+?)\s+til\s+(?:åpent\s+)?(?:møte|webinar|befaring)',
        r'(.+?)\s+(?:inviteres|ønskes velkommen)\s+til\s+(?:åpent\s+)?(?:møte|webinar|befaring)',
        r'(.+?)\s+kan\s+(?:også\s+)?reservere\s+tidspunkt\s+for\s+(?:egen\s+)?samtale']
    for c in book['candidates']:
        if c['kind']!='passage':continue
        for field,patterns in [('audience',consultation),('event_audience',event)]:
            if any(people(m[1]) for pattern in patterns for m in re.finditer(pattern,c['quote'],re.I|re.S)):
                eligible[field].add(c['id'])
    # Prefer the complete qualified span over a prefix line that omits a wrapped
    # exception/inclusion. Scope by common start, not an unrelated paragraph cue.
    passages=[c for c in book['candidates'] if c['kind']=='passage']
    for field in eligible:
        remove=set()
        for short in passages:
            if short['id'] not in eligible[field]:continue
            for full in passages:
                if full['id'] in eligible[field] and full['start']==short['start'] and full['end']>short['end']:
                    suffix=full['quote'][len(short['quote']):]
                    if re.search(r'\b(?:unntatt|bortsett fra|med unntak|inkludert)\b',suffix,re.I):remove.add(short['id'])
        eligible[field]-=remove
    return eligible
