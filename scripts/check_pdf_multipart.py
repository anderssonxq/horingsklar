"""Offline fixed-question coverage comparison; no model or PDF admission.

Baseline is f674bf7's width-repaired whole-question BM25. Coverage expectations
are agent-prepared source observations, not independent human gold labels.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.check_pdf_retrieval import QUESTIONS,ranked,selected
from horingsklar.common import sha
from horingsklar.pdf_document import passages,question_clauses,rank_passages,retrieve,retrieve_single,select_passages,verify_quote


def synthetic_cases():
    def doc(texts):
        result={'sha256':sha(json.dumps(texts).encode()),'pages':[
            {'number':i,'printed_label':str(i),'text':text,'readable':True} for i,text in enumerate(texts,1)]}
        result['passages']=passages(result);return result
    return [
        ('synthetic-library','Hva er åpningstidene for biblioteket, og hvilke vilkår gjelder for verkstedet?',
         doc(['Åpningstidene for biblioteket er 10 til 18.']+
             ['Åpningstidene for biblioteket omtales i denne oversikten.']*7+
             ['Vilkår for verkstedet: Barn må ha følge av en voksen.']),[1,9]),
        ('synthetic-museum','Hvor ligger inngangen til museet, og når stenger billettsalget?',
         doc(['Inngangen til museet ligger på nordsiden.']+
             ['Inngangen til museet ligger ved utstillingsområdet.']*7+
             ['Billettsalget stenger klokken 16.']),[1,9])]


def brief(rows):
    return [{'id':p['id'],'page':p['page'],'start':p['start'],'end':p['end'],
             'score':p['retrieval_score'],'coverage_clause':p.get('coverage_clause'),
             'clause_rank':p.get('clause_rank')} for p in rows]


def compare(document,question):
    baseline=selected(ranked(document,question,'compound_and_condition'),question)
    assert baseline==retrieve_single(document,question)
    candidate=retrieve(document,question);clauses=question_clauses(question)
    # Reproduce rejected top-one-per-clause candidate with the same bounds.
    first=rank_passages(document,question)[:1]
    topone=select_passages(first+[r[0] for c in clauses if (r:=rank_passages(document,c))]+rank_passages(document,question)) if len(clauses)>1 else baseline
    for rows in (baseline,topone,candidate):
        assert len(rows)<=6 and sum(len(p['quote']) for p in rows)<=7000
        assert len({p['id'] for p in rows})==len(rows)
        for p in rows:verify_quote(document,p)
    original={p['id'] for p in baseline};chosen={p['id'] for p in candidate}
    ranking=rank_passages(document,question)
    return {'question':question,'clauses':clauses,'baseline_ranking':brief(ranking),
        'clause_rankings':[brief(rank_passages(document,c)) for c in clauses],
        'baseline_selected':brief(baseline),'top_one_candidate':brief(topone),'balanced_selected':brief(candidate),
        'baseline_characters':sum(len(p['quote']) for p in baseline),'balanced_characters':sum(len(p['quote']) for p in candidate),
        'added':sorted(chosen-original),'removed':sorted(original-chosen),'retained_baseline':len(original&chosen)}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--document',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();raw=args.document.read_bytes();document=json.loads(raw)
    report={'agent_prepared':True,'independent_gold':False,'new_model_requests':0,'baseline_commit':'f674bf77c8dc62431fc34b046ce27f9cd1b28e5f',
        'document_sha256':document['sha256'],'document_json_sha256':hashlib.sha256(raw).hexdigest(),
        'real_document':[compare(document,q) for q in QUESTIONS],'synthetic':[]}
    assert document['sha256']=='0f25a691577e2a8b421ad72f03ae169ec56fdd7d0d6b2e3bd2b0b4591a549706'
    rationale='p5_c6e31008c1b5d983013d';speed='p11_f7b3c460c339b606df77'
    case=report['real_document'][3]
    assert case['baseline_ranking'][7]['id']==speed
    assert rationale in {p['id'] for p in case['balanced_selected']} and speed in {p['id'] for p in case['balanced_selected']}
    assert speed not in {p['id'] for p in case['top_one_candidate']}
    case['coverage_assessment']={'rationale_with_agricultural_tradeoff':True,'speed_assumption_risk_and_enforcement_scope':True,
        'climate_tradeoff_retained':any(p['page']==7 and p['start']==1016 for p in case['balanced_selected']),
        'baseline_rationale_rank':1,'baseline_speed_rank':8,'second_clause_speed_rank':2,'balanced_rationale_position':1,'balanced_speed_position':4,
        'lost_context':'General climate introduction; the more specific climate trade-off passage is retained.'}
    for i,case in enumerate(report['real_document']):
        if i!=3:assert case['baseline_selected']==case['balanced_selected']
    # Source-based development expectations: test-only page spans, never lookup
    # rules in the production retriever. Evaluate both needs, not mere inclusion.
    spans={0:[(1,176,307)],1:[(10,765,887)],2:[(12,724,1082)],
           3:[(5,431,679),(11,202,776)],4:[(1,775,871)],5:[(6,155,557)]}
    for i,expected in spans.items():
        case=report['real_document'][i]
        case['expected_source_spans']=[{'page':page,'start':a,'end':b} for page,a,b in expected]
        for mode in ('baseline_selected','balanced_selected'):
            covered=[any(p['page']==page and p['start']<=a and p['end']>=b for p in case[mode]) for page,a,b in expected]
            case[mode+'_span_coverage']=covered
            if mode=='balanced_selected':assert all(covered)
    for i in (6,7):
        report['real_document'][i]['coverage_assessment']='Unsupported numerical answer remains unsupported; unchanged generic context is not evidence of an answer. No answer generated.'
    for name,question,doc,expected_pages in synthetic_cases():
        case=compare(doc,question);pages={p['page'] for p in case['balanced_selected']}
        assert set(expected_pages)<=pages
        case['baseline_already_covers_both']=set(expected_pages)<={p['page'] for p in case['baseline_selected']}
        case.update(name=name,expected_pages=expected_pages,synthetic_source_pages=[p['text'] for p in doc['pages']],coverage_assessment='Both separate source facts and their qualifications reach the context.')
        report['synthetic'].append(case)
    # Verify the baseline against saved real user inputs, never rewrite them.
    report['saved_baselines_reproduced']=[]
    for run in args.document.parents[3].joinpath('pdf-questions').iterdir():
        q=json.loads((run/'question.json').read_bytes())['question'];saved=json.loads((run/'retrieval.json').read_bytes())['passages']
        if saved and saved[0].get('retrieval_method')=='BM25/width-alias/existing-heading-0.8-v1':
            assert saved==retrieve_single(document,q)
            report['saved_baselines_reproduced'].append(run.name)
    assert args.document.read_bytes()==raw
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x',encoding='utf-8') as stream:json.dump(report,stream,ensure_ascii=False,indent=2)
    print('Offline coverage comparison passed:',args.out)
    for case in report['real_document']+report['synthetic']:
        print(case['question']);print(' baseline',[(p['page'],p['start']) for p in case['baseline_selected']]);print(' balanced',[(p['page'],p['start']) for p in case['balanced_selected']])


if __name__=='__main__':main()
