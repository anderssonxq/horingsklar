"""Narrow observable citation checks; not a verifier of paraphrase semantics."""
from .evidence import DATE_RE,REFERENCE
from .v2 import parts
import re


def summary_evidence(book):
    """Conservative complete-sentence support; bare headings are not summaries."""
    return {c['id'] for c in book['candidates'] if c['kind']=='passage'
            and re.search(r'[.!?][»”"\']?$',c['quote'].strip())
            and len(re.findall(r'\w+',c['quote']))>=4}


def submission_evidence(book):
    """Only passages with an explicit response/submission instruction are eligible."""
    eligible=set()
    for c in book['candidates']:
        if c['kind']!='passage':continue
        text=c['quote']
        response=re.search(r'\b(?:innspill|merknader|høringssvar|uttalelser|svar)\b',text,re.I)
        instruction=re.search(r'\b(?:send(?:es)?|lever(?:es)?|merkes|svarskjema(?:et)?|skriftlig)\b',text,re.I)
        if response and instruction:eligible.add(c['id'])
    return eligible


def review_overview(book,overview):
    candidates={c['id']:c for c in book['candidates']};warnings=[]
    for field,rows in overview.items():
        for index,row in enumerate(rows):
            cited=[parts(m[0]) for ident in row['evidence'] for m in DATE_RE.finditer(candidates[ident]['quote'])]
            dates=[parts(m[0]) for m in DATE_RE.finditer(row['text'])]
            stated_refs={m['number'] for m in REFERENCE.finditer(row['text'])}
            cited_refs={m['number'] for ident in row['evidence'] for m in REFERENCE.finditer(candidates[ident]['quote'])}
            if not stated_refs.issubset(cited_refs):
                warnings.append({'field':field,'index':index,'code':'narrative_reference_not_in_cited_passage',
                    'message':'En saksreferanse i denne setningen finnes ikke i de valgte støttesitatene. Bruk saksreferansefeltet og den offisielle kilden for svarinstruksjoner.'})
            if any(not any(d['date']==c['date'] and (d['time']['state']=='unspecified' or d['time']==c['time']) for c in cited) for d in dates):
                warnings.append({'field':field,'index':index,'code':'narrative_date_not_in_cited_passage',
                    'message':'En dato i denne setningen finnes ikke i de valgte støttesitatene. Bruk frist-/hendelsesfeltene og kontroller kilden.'})
            elif field=='summary' and dates:
                warnings.append({'field':field,'index':index,'code':'summary_repeats_date',
                    'message':'Denne omtalen gjentar en dato. Kontroller datoen i det separate frist-/hendelsesfeltet.'})
    return {'status':'needs_specific_review' if warnings else 'draft','warnings':warnings,
            'paraphrase_truth_verified':False}
