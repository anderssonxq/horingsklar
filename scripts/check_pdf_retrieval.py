"""Offline local-document retrieval comparison. No model/runtime or admission.

The document and source quotations stay local. The JSON report contains rankings,
not a human gold label or a model-answer evaluation. Baseline is the unchanged
BM25 implementation from 05836f6, with its original stored retrieval terms.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from horingsklar.pdf_document import POLICY,tokens,retrieval_tokens,condition_weight,retrieve_single as retrieve,verify_quote

QUESTIONS=[
    'Hvilken vegbredde er planlagt på fv. 33 mellom Skreia og Bilitt?',
    'Hva er eksisterende vegbredde på fv. 33 mellom Skreia og Bilitt?',
    'Kan jeg fortsatt ferdes til fots eller på sykkel langs den gamle jernbanelinja, og hvordan blir turen endret mellom gartneriet ved Bilitt og Skogtun?',
    'Hvorfor ble kort omlegging valgt, og hvilket forbehold gir planen om trafikantenes fartsnivå etter utbedringen?',
    'Hvor mange bussholdeplasser er det i dag, og hvor mange planlegges som erstatning?',
    'Er signalregulert gangfelt ved Bilitt endelig godkjent, og hva må til for å kunne etablere det ved 60 km/t?',
    'Hvor mange minutter kortere blir reisetiden mellom Skreia og Bilitt etter utbedringen?',
    'Hva er prosjektets kostnad i kroner?']


def ranked(document,question,candidate):
    tokenize=tokens if candidate=='baseline' else retrieval_tokens
    query=Counter(tokenize(question));rows=document['passages'];n=len(rows)
    terms=[Counter(p['retrieval_text'].split() if candidate=='baseline' else tokenize(p['quote'])) for p in rows]
    lengths=[sum(t.values()) for t in terms];avg=sum(lengths)/max(n,1)
    df={w:sum(w in row for row in terms) for w in query};result=[]
    for p,tf,length in zip(rows,terms,lengths):
        score=sum(math.log(1+(n-df[w]+.5)/(df[w]+.5))*tf[w]*2.5/(tf[w]+1.5*(.25+.75*length/max(avg,1))) for w in query if tf[w])
        if candidate=='compound_and_condition':score*=condition_weight(question,p['quote'])
        if score>0:result.append((score,p))
    return sorted(result,key=lambda x:(-x[0],x[1]['page'],x[1]['start']))


def selected(ranking,question=None):
    result=[];chars=0
    for score,p in ranking:
        if len(result)>=POLICY['max_passages']:break
        if chars+len(p['quote'])>POLICY['max_context_chars']:continue
        row={**p,'bm25_score':round(score,6)}
        if question is not None:
            weight=condition_weight(question,p['quote'])
            row.update(bm25_score=round(score/weight,6),retrieval_score=round(score,6),
                condition_weight=weight,retrieval_method='BM25/width-alias/existing-heading-0.8-v1')
        result.append(row);chars+=len(p['quote'])
    return result


def compare(document):
    report={'agent_prepared':True,'human_gold':False,'model_requests':0,'document_sha256':document['sha256'],
        'passage_count':len(document['passages']),'limits':{k:POLICY[k] for k in ('max_passages','max_context_chars')},'questions':[]}
    for question in QUESTIONS:
        entry={'question':question,'candidates':{}}
        for candidate in ('baseline','compound','compound_and_condition'):
            ranking=ranked(document,question,candidate);rows=selected(ranking,question if candidate=='compound_and_condition' else None)
            if candidate=='compound_and_condition':assert rows==retrieve(document,question)
            for p in rows:verify_quote(document,p)
            ids={p['id'] for p in rows}
            entry['candidates'][candidate]={'selected_characters':sum(len(p['quote']) for p in rows),'ranking':[
                {'rank':i,'score':round(score,6),'id':p['id'],'excerpt_page':p['page'],
                 'original_page':document['pages'][p['page']-1].get('original_page'),'start':p['start'],'end':p['end'],'selected':p['id'] in ids}
                for i,(score,p) in enumerate(ranking,1)]}
        report['questions'].append(entry)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--document',type=Path,required=True,help='Existing saved document.json; read only')
    parser.add_argument('--out',type=Path,required=True,help='New comparison JSON; refuses overwrite')
    args=parser.parse_args();raw=args.document.read_bytes();document=json.loads(raw)
    report=compare(document)
    # Exact local failure regression, not a runtime document-specific rule.
    assert document['sha256']=='0f25a691577e2a8b421ad72f03ae169ec56fdd7d0d6b2e3bd2b0b4591a549706'
    first=report['questions'][0]['candidates']
    expected='p1_bc29d977dd540512263b'
    baseline=next(p for p in first['baseline']['ranking'] if p['id']==expected)
    assert baseline['rank']==7 and baseline['score']==2.995175 and not baseline['selected']
    assert first['compound_and_condition']['ranking'][0]['id']==expected
    assert report['questions'][1]['candidates']['compound_and_condition']['ranking'][0]['excerpt_page']==10
    assert report['questions'][2]['candidates']['compound_and_condition']['ranking'][0]['excerpt_page']==12
    for entry in report['questions'][2:]:
        assert entry['candidates']['baseline']==entry['candidates']['compound_and_condition']
    saved=args.document.parents[3]/'pdf-questions' # Optional outside original layout.
    report['saved_baseline_matches']=[]
    report['saved_width_repair_matches']=[]
    for path in sorted(saved.glob('*/question.json')):
        question=json.loads(path.read_bytes())['question']
        if question in QUESTIONS:
            previous=json.loads((path.parent/'retrieval.json').read_bytes())['passages']
            method=previous[0].get('retrieval_method') if previous else None
            if method is None:
                assert previous==selected(ranked(document,question,'baseline'))
                report['saved_baseline_matches'].append(path.parent.name)
            elif method=='BM25/width-alias/existing-heading-0.8-v1':
                assert previous==selected(ranked(document,question,'compound_and_condition'),question)
                report['saved_width_repair_matches'].append(path.parent.name)
    assert args.document.read_bytes()==raw
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x',encoding='utf-8') as stream:json.dump(report,stream,ensure_ascii=False,indent=2)
    print('Offline comparison passed:',args.out)
    for entry in report['questions']:
        print(entry['question'])
        for name,value in entry['candidates'].items():print(' ',name,[(p['rank'],p['excerpt_page'],p['score']) for p in value['ranking'] if p['selected']])


if __name__=='__main__':main()
