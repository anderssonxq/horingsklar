"""Offline production-retrieval diagnostics. Never admits, tokenizes or generates."""
import argparse
from collections import Counter
import copy
import csv
from datetime import date,datetime,timezone
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import time
from .common import PROJECT_ROOT,Failure,canonical,read_json,sha
from .admission import privacy_backstop
from .pdf_privacy import pdf_prose_backstop
from .pdf_document import POLICY,passages,retrieve,verify_quote,pdf_privacy_backstop

VERSION='retrieval-evaluation-2'
CATEGORIES={'single_fact','condition_negation','existing_vs_proposed','multipart','typo_variant','unsupported_unknown'}
SCORING={
    'version':VERSION,
    'stage':'pre_token_fitting_production_selection',
    'page_hit':'Any selected passage on an expected physical page; coarse location only.',
    'span_coverage':'Exact source characters at [start,end), fully contained in the union of selected intervals on that physical page; adjacent/overlapping intervals can combine, gaps cannot.',
    'logic':'Alternatives within an evidence requirement are OR. Requirements within a component and components within a question are ALL required.',
    'denominators':'Unknown/unverified human keys and unsupported cases excluded. Agent synthetic controls have separate diagnostic denominators, never human gold. Base families and typo variants reported separately.',
    'case_status':'Provisional cases are always unassessable. Aggregates otherwise combine case statuses within a supplied file; use separate regression/new-question files and runs.',
    'unsupported':'Returned candidates do not demonstrate absence or correct model abstention.',
    'answer_evaluation':False,
}


def need(condition,code):
    if not condition:raise Failure(code)


def identifier(value):
    return isinstance(value,str) and re.fullmatch(r'[a-zA-Z][a-zA-Z0-9_-]{0,79}',value) is not None


def digest(path,limit):
    need(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=limit,'evaluation_file_bounds')
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(65536),b''):h.update(block)
    return h.hexdigest()


def load_document(record_path,pdf_path):
    record_hash=digest(record_path,POLICY['max_extract_result_bytes']*4)
    doc=read_json(record_path,POLICY['max_extract_result_bytes']*4)
    need(isinstance(doc,dict) and re.fullmatch('[0-9a-f]{64}',doc.get('sha256','')),'evaluation_document_hash')
    pdf_hash=digest(pdf_path,POLICY['max_file_bytes'])
    need(pdf_hash==doc['sha256'],'evaluation_document_hash')
    need(doc.get('id')=='pdf_'+pdf_hash[:32],'evaluation_document_id')
    if 'bytes' in doc:need(doc['bytes']==pdf_path.stat().st_size,'evaluation_document_bytes')
    need(isinstance(doc.get('pages'),list) and 0<len(doc['pages'])<=POLICY['max_pages'],'evaluation_pages')
    total=0
    for n,page in enumerate(doc['pages'],1):
        need(page['number']==n and type(page['number']) is int and isinstance(page['text'],str)
             and type(page['readable']) is bool,'evaluation_pages')
        total+=len(page['text'])
        need(len(page['text'])<=POLICY['max_page_chars'] and total<=POLICY['max_total_chars'],'evaluation_text_bounds')
        mapping=page.get('original_page')
        need(mapping is None or type(mapping) is int and 1<=mapping<=POLICY['max_original_page_number'],'evaluation_page_mapping')
    pdf_privacy_backstop({'metadata':doc.get('metadata',{}),'pages':doc['pages']})
    prep=doc.get('preparation')
    if prep:need(prep['prepared_sha256']==pdf_hash and re.fullmatch('[0-9a-f]{64}',prep['original_sha256']),'evaluation_preparation_hash')
    review=doc.get('review',{});human=review.get('human_review')
    recorded_review=review.get('kind')=='reviewed_local_file' and isinstance(human,dict) and human.get('actor')=='user' and human.get('document_sha256')==pdf_hash
    if human and human.get('original_pages') is not None:
        need(human['original_pages']==[p.get('original_page') for p in doc['pages']],'evaluation_review_page_mapping')
    index_kind='retained_saved_index' if 'passages' in doc else 'constructed_in_memory_with_production_passages'
    if 'passages' not in doc:doc['passages']=passages(doc)
    need(isinstance(doc['passages'],list) and 0<len(doc['passages'])<=10000,'evaluation_index')
    need(len({p['id'] for p in doc['passages']})==len(doc['passages']),'evaluation_duplicate_passage')
    for row in doc['passages']:verify_quote(doc,row)
    identity={'document_sha256':pdf_hash,'record_sha256':record_hash,
        'original_sha256':prep.get('original_sha256') if prep else None,
        'preparation_version':prep.get('version') if prep else None,
        'preparation_provenance_available':bool(prep),
        'existing_source_review_recorded':recorded_review,
        'physical_pages':list(range(1,len(doc['pages'])+1)),
        'original_pages':[p.get('original_page') for p in doc['pages']],
        'page_labels':[p.get('printed_label') for p in doc['pages']],
        'index_kind':index_kind,'passages':len(doc['passages']),
        'page_text_sha256':sha(canonical([p['text'] for p in doc['pages']])),
        'index_sha256':sha(canonical(doc['passages']))}
    return doc,identity


def verification(value):
    need(isinstance(value,dict) and value.get('status') in ('unverified','verified'),'evaluation_verification')
    if value['status']=='unverified':
        need(value.get('date') is None and value.get('reviewer_code') is None,'evaluation_unverified_attestation')
    else:
        need(isinstance(value.get('reviewer_code'),str) and re.fullmatch(r'R[1-9][0-9]?',value['reviewer_code']),'evaluation_reviewer_code')
        try:date.fromisoformat(value['date'])
        except (ValueError,TypeError):raise Failure('evaluation_verification_date')


def resolve_span(doc,value,scope):
    need(isinstance(value,dict),'evaluation_expected_span')
    n=value['page'];quote=value['quote']
    need(type(n) is int and n in scope and isinstance(quote,str) and 0<len(quote)<=POLICY['max_page_chars'],'evaluation_expected_span')
    text=doc['pages'][n-1]['text'];a=value.get('start');b=value.get('end')
    if a is None and b is None:
        a=text.find(quote)
        need(a>=0 and text.find(quote,a+1)<0,'evaluation_span_offsets_required')
        b=a+len(quote)
    need(type(a) is int and type(b) is int and 0<=a<b<=len(text) and text[a:b]==quote,'evaluation_expected_span_binding')
    # A detached quotation may contain a planning identifier. Validate its
    # actual full page (including label/metadata) under the unchanged PDF policy,
    # never a regex exemption on the quotation or on separately authored prose.
    pdf_privacy_backstop({'metadata':doc.get('metadata',{}),'pages':[doc['pages'][n-1]]})
    return {'page':n,'start':a,'end':b,'quote':quote}


def load_questions(path,doc,identity):
    source_hash=digest(path,1000000);value=read_json(path,1000000)
    need(value.get('schema_version')==1 and identifier(value.get('id')),'evaluation_question_contract')
    need(value.get('purpose') in ('human_evaluation','synthetic_controls') and value.get('status') in ('provisional','frozen','development'),'evaluation_set_status')
    bound=value['document']
    for field in ('document_sha256','record_sha256','original_sha256','physical_pages','original_pages'):
        need(bound.get(field)==identity[field],'evaluation_question_document_binding')
    privacy_backstop({k:v for k,v in value.items() if k not in ('document','cases')})
    privacy_backstop({k:v for k,v in bound.items() if k not in ('document_sha256','record_sha256','original_sha256','physical_pages','original_pages')})
    need(isinstance(value.get('cases'),list) and 0<len(value['cases'])<=200,'evaluation_case_count')
    need(len({c['id'] for c in value['cases']})==len(value['cases']),'evaluation_duplicate_case')
    cases=copy.deepcopy(value['cases']);families={}
    synthetic=doc.get('review',{}).get('kind')=='original_project_synthetic' and doc['review'].get('human_review') is None
    if value['purpose']=='synthetic_controls':need(synthetic,'evaluation_synthetic_source_required')
    for case in cases:
        need(identifier(case['id']) and identifier(case['family_id']),'evaluation_case_id')
        need(case['category'] in CATEGORIES and case['variant'] in ('base','typo'),'evaluation_category')
        need((case['category']=='typo_variant')==(case['variant']=='typo'),'evaluation_typo_category')
        need(case['status'] in ('provisional','development_regression','newly_frozen'),'evaluation_case_status')
        need(case['answerability'] in ('answerable','unsupported','unknown'),'evaluation_answerability')
        need(case['expected_evidence_origin'] in ('human_key','provisional','synthetic_control'),'evaluation_evidence_origin')
        need(case['document_sha256']==doc['sha256'],'evaluation_case_document_hash')
        scope=case['scope_pages']
        need(isinstance(scope,list) and bool(scope) and all(type(p) is int and p in identity['physical_pages'] for p in scope)
             and scope==sorted(set(scope)),'evaluation_case_scope')
        need(isinstance(case['question'],str) and 0<len(case['question'].strip())<=POLICY['max_question_chars'],'evaluation_question_size')
        verification(case['human_verification'])
        if case['human_verification']['status']=='verified':need(case['expected_evidence_origin']=='human_key','evaluation_evidence_origin')
        if case['expected_evidence_origin']=='synthetic_control':need(value['purpose']=='synthetic_controls','evaluation_evidence_origin')
        components=case['components'];need(isinstance(components,list) and len(components)<=12,'evaluation_components')
        need(len({c['id'] for c in components})==len(components),'evaluation_duplicate_component')
        need(bool(components)==(case['answerability']=='answerable'),'evaluation_components')
        if case['category']=='multipart' and case['answerability']=='answerable':need(len(components)>=2,'evaluation_multipart_components')
        authored_components=copy.deepcopy(components)
        for component_index,component in enumerate(components):
            need(identifier(component['id']) and isinstance(component['expected_answer'],str) and bool(component['expected_answer'].strip()),'evaluation_component')
            need(isinstance(component['qualifications'],list) and all(isinstance(q,str) and q.strip() for q in component['qualifications']),'evaluation_qualifications')
            pdf_prose_backstop([component['expected_answer'],component['qualifications']])
            authored_components[component_index]['expected_answer']='Checked PDF prose.'
            authored_components[component_index]['qualifications']=[]
            needs=component['evidence_requirements']
            need(isinstance(needs,list) and 0<len(needs)<=12,'evaluation_evidence_requirements')
            for requirement_index,requirement in enumerate(needs):
                alts=requirement['alternatives']
                need(isinstance(alts,list) and 0<len(alts)<=12,'evaluation_alternatives')
                requirement['alternatives']=[resolve_span(doc,s,scope) for s in alts]
                for alternative in authored_components[component_index]['evidence_requirements'][requirement_index]['alternatives']:
                    # Only this exact, successfully bound/source-checked string
                    # is excluded from the generic prose check. Extra authored
                    # fields on components/requirements/spans remain checked.
                    alternative['quote']='Bound PDF quotation checked in its original page context.'
        if case['answerability']=='unsupported':need(isinstance(case.get('unsupported_scope_explanation'),str) and bool(case['unsupported_scope_explanation'].strip()),'evaluation_unsupported_scope')
        pdf_prose_backstop([case['question'],case.get('unsupported_scope_explanation')])
        privacy_backstop(authored_components)
        privacy_backstop({k:v for k,v in case.items() if k not in ('question','components','unsupported_scope_explanation','document_sha256')})
        families.setdefault(case['family_id'],[]).append(case)
    for family in families.values():
        base=[c for c in family if c['variant']=='base'];need(len(base)==1,'evaluation_family_base')
        for variant in family:
            for key in ('components','scope_pages','answerability'):
                need(variant[key]==base[0][key],'evaluation_family_expectations')
    ready=value['purpose']=='synthetic_controls' or identity['existing_source_review_recorded'] and value['status']=='frozen' and all(
        c['status']!='provisional' and c['human_verification']['status']=='verified'
        and c['expected_evidence_origin']=='human_key' for c in cases)
    return value,cases,{'question_set_sha256':source_hash,'run_allowed':ready,
        'human_verified_cases':sum(c['human_verification']['status']=='verified' for c in cases),
        'cases':len(cases),'base_families':len(families),'typo_variants':sum(c['variant']=='typo' for c in cases)}


def span_covered(span,rows):
    position=span['start']
    for a,b in sorted((r['start'],r['end']) for r in rows if r['page']==span['page']):
        if b<=position:continue
        if a>position:return False
        position=b
        if position>=span['end']:return True
    return False


def assess(case,rows,purpose):
    domain='human_verified' if case['human_verification']['status']=='verified' and case['expected_evidence_origin']=='human_key' else (
        'synthetic_controls' if purpose=='synthetic_controls' and case['expected_evidence_origin']=='synthetic_control' else None)
    provisional=case['status']=='provisional'
    eligible=not provisional and domain is not None and case['answerability']=='answerable'
    components=[];expected_pages=set();covered_requirements=0;total_requirements=0
    for c in case['components']:
        requirements=[]
        for req in c['evidence_requirements']:
            alternatives=[{**s,'covered':span_covered(s,rows) if eligible else None} for s in req['alternatives']]
            expected_pages.update(s['page'] for s in alternatives)
            covered=any(s['covered'] for s in alternatives) if eligible else None
            total_requirements+=1;covered_requirements+=int(covered is True)
            requirements.append({'alternatives':alternatives,'covered':covered})
        components.append({'id':c['id'],'expected_answer':c['expected_answer'],'qualifications':c['qualifications'],
            'covered':all(r['covered'] for r in requirements) if eligible else None,'evidence_requirements':requirements})
    return {'domain':domain,'assessable':eligible,
        'exclusion':None if eligible else 'provisional_case' if provisional else 'unsupported_not_an_abstention_test' if case['answerability']=='unsupported' else 'unknown_answerability' if case['answerability']=='unknown' else 'unverified_or_provisional_key',
        'expected_pages':sorted(expected_pages),'expected_page_hit':bool({r['page'] for r in rows}&expected_pages) if eligible else None,
        'requirements_covered':covered_requirements if eligible else None,'requirements_total':total_requirements if eligible else None,
        'components':components,'all_components_covered':all(c['covered'] for c in components) if eligible else None}


def summarize(cases):
    def scores(rows):
        scored=[r for r in rows if r['coverage']['assessable']];multipart=[r for r in scored if r['category']=='multipart']
        ratio=lambda n,d:{'numerator':n,'denominator':d,'fraction':n/d if d else None}
        return {'cases':len(rows),'assessable':len(scored),'excluded':dict(Counter(r['coverage']['exclusion'] for r in rows if not r['coverage']['assessable'])),
            'expected_page_hit':ratio(sum(r['coverage']['expected_page_hit'] for r in scored),len(scored)),
            'required_span_coverage':ratio(sum(r['coverage']['requirements_covered'] for r in scored),sum(r['coverage']['requirements_total'] for r in scored)),
            'all_components_covered':ratio(sum(r['coverage']['all_components_covered'] for r in scored),len(scored)),
            'multipart_all_components':ratio(sum(r['coverage']['all_components_covered'] for r in multipart),len(multipart))}
    result={}
    for domain in ('human_verified','synthetic_controls'):
        rows=[r for r in cases if r['coverage']['domain']==domain]
        result[domain]={'base_questions':scores([r for r in rows if r['variant']=='base']),
            'typo_variants':scores([r for r in rows if r['variant']=='typo']),
            'by_category':{c:scores([r for r in rows if r['category']==c]) for c in sorted({r['category'] for r in cases})}}
    result['category_population']={c:{'cases':sum(r['category']==c for r in cases),
        'not_assessable':sum(r['category']==c and not r['coverage']['assessable'] for r in cases)} for c in sorted({r['category'] for r in cases})}
    result['not_assessable_cases']=[r['id'] for r in cases if not r['coverage']['assessable']]
    return result


def paired(cases):
    result=[]
    for family in sorted({r['family_id'] for r in cases}):
        rows=[r for r in cases if r['family_id']==family];base=next(r for r in rows if r['variant']=='base')
        for typo in (r for r in rows if r['variant']=='typo'):
            a=base['coverage'];b=typo['coverage'];ok=a['assessable'] and b['assessable'] and a['domain']==b['domain']
            outcome='not_assessable' if not ok else 'both_complete' if a['all_components_covered'] and b['all_components_covered'] else (
                'degraded' if a['all_components_covered'] else 'improved' if b['all_components_covered'] else 'both_incomplete')
            result.append({'family_id':family,'base_id':base['id'],'typo_id':typo['id'],'domain':a['domain'] if ok else None,
                'outcome':outcome,'base_page_hit':a['expected_page_hit'],'typo_page_hit':b['expected_page_hit'],
                'base_complete':a['all_components_covered'],'typo_complete':b['all_components_covered']})
    return {'pairs':result,'outcomes':dict(Counter(r['outcome'] for r in result)),
        'assessable_pairs':sum(r['outcome']!='not_assessable' for r in result),'pair_count':len(result),
        'base_family_count':len({r['family_id'] for r in cases}),'variants_are_independent_questions':False}


def load_history(specs,cases,doc):
    result={};by_id={c['id']:c for c in cases}
    for spec in specs:
        ident,separator,folder=spec.partition('=')
        need(separator and ident in by_id and ident not in result,'evaluation_history_argument')
        folder=Path(folder);files={name:folder/(name+'.json') for name in ('question','result','retrieval','metadata')}
        values={name:read_json(path,POLICY['max_extract_result_bytes']*4) for name,path in files.items()}
        q=values['question'];saved=values['result'];case=by_id[ident]
        need(q['document_sha256']==saved['document_sha256']==doc['sha256'] and q['question']==case['question'],'evaluation_history_binding')
        initial=values['retrieval']['passages'];ids=saved.get('retrieved_passage_ids')
        for row in initial:verify_quote(doc,row)
        need(len({r['id'] for r in initial})==len(initial),'evaluation_history_binding')
        by_passage={r['id']:r for r in initial}
        if ids is not None:need(len(ids)==len(set(ids)) and all(i in by_passage for i in ids),'evaluation_history_binding')
        messages=folder/'pdf_answer/messages.json';sent_verified=False
        if messages.is_file() and ids is not None:
            chat=read_json(messages,POLICY['max_extract_result_bytes'])
            supplied=json.loads(chat[1]['content'])['passages']
            need([p['id'] for p in supplied]==ids and all(p['text']==by_passage[p['id']]['quote'] for p in supplied),'evaluation_history_context')
            files['messages']=messages;sent_verified=True
        result[ident]={'run_id':folder.name,'historical_code_sha':values['metadata'].get('source_commit'),
            'historical_code_sha_status':'recorded' if values['metadata'].get('source_commit') else 'not_recorded_do_not_attribute_current_code',
            'files_sha256':{k:digest(p,POLICY['max_extract_result_bytes']*4) for k,p in files.items()},
            'initial':initial,'retained':None if ids is None else [by_passage[i] for i in ids],
            'cited_ids':[c['id'] for c in saved['citations']],'sent_messages_binding_checked':sent_verified}
    return result


def code_identity():
    def git(*args):return subprocess.check_output(['git',*args],cwd=PROJECT_ROOT,text=True,encoding='utf-8',stderr=subprocess.DEVNULL).strip()
    head=dirty=None
    try:
        if Path(git('rev-parse','--show-toplevel')).resolve()==PROJECT_ROOT.resolve():
            head=git('rev-parse','HEAD')
            dirty=bool(git('status','--porcelain','--untracked-files=normal'))
    except (OSError,subprocess.SubprocessError):
        head=dirty=None
    paths=['horingsklar/retrieval_evaluation.py','horingsklar/pdf_document.py','horingsklar/pdf_policy.py','horingsklar/common.py','horingsklar/admission.py','horingsklar/pdf_privacy.py','horingsklar/privacy_patterns.py','config/pdf-product-policy.json']
    return {'git_sha':head,'working_tree_dirty':dirty,'files_sha256':{p:sha((PROJECT_ROOT/p).read_bytes()) for p in paths}}


def selected_rows(doc,rows):
    for row in rows:verify_quote(doc,row)
    need(len(rows)<=POLICY['max_passages'] and sum(len(r['quote']) for r in rows)<=POLICY['max_context_chars'],'evaluation_selection_bounds')
    need(len({r['id'] for r in rows})==len(rows),'evaluation_duplicate_passage')
    return [{**r,'physical_page':r['page'],'original_page':doc['pages'][r['page']-1].get('original_page')} for r in rows]


def evaluate(args):
    need(not args.out.exists(),'evaluation_output_exists')
    doc,source=load_document(args.document,args.pdf)
    question_set,cases,validation=load_questions(args.questions,doc,source)
    if args.mode=='run':need(validation['run_allowed'],'evaluation_key_not_frozen_or_verified')
    history=load_history(args.historical_run,cases,doc)
    manifest={'version':VERSION,'created_at':datetime.now(timezone.utc).isoformat(),'mode':args.mode,
        'code':code_identity(),'source':source,'question_set':{'id':question_set['id'],'purpose':question_set['purpose'],
            'status':question_set['status'],**validation},'expected_evidence':cases,'scoring':SCORING,
        'policy':dict(POLICY),'historical_inputs':{i:{k:v for k,v in h.items() if k not in ('initial','retained')} for i,h in history.items()},
        'environment':{'python':platform.python_version(),'platform':platform.platform(),'machine':platform.machine()},
        'new_model_requests':0,'token_preparation_requests':0,'source_network_requests':0}
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/'freeze.json').write_bytes(canonical(manifest))  # Before any production retrieval call.
    rows=[]
    for c in cases:
        entry={k:c[k] for k in ('id','family_id','variant','category','question','status','answerability','human_verification','scope_pages')}
        if args.mode=='run':
            start=time.perf_counter();selection=retrieve(doc,c['question']);seconds=time.perf_counter()-start
            selection=selected_rows(doc,selection)
            entry.update(selection=selection,selected_passage_count=len(selection),distinct_page_count=len({r['page'] for r in selection}),
                selected_character_total=sum(len(r['quote']) for r in selection),retrieval_seconds=seconds,
                coverage=assess(c,selection,question_set['purpose']),selection_stage='pre_token_fitting',
                retrieval_scope_pages=source['physical_pages'])
            if c['id'] in history:
                h=history[c['id']];final=h['retained']
                entry['historical_audit']={**{k:v for k,v in h.items() if k not in ('initial','retained')},
                    'initial_selected_passages':selected_rows(doc,h['initial']),
                    'final_context_passages':selected_rows(doc,final) if final is not None else None,
                    'final_context_coverage':assess(c,final,question_set['purpose']) if final is not None else None,
                    'unavailable_reason':'historical_retained_ids_missing' if final is None else None,
                    'stage':'historical_final_context_not_current_execution'}
        else:entry['validation']='valid';entry['run_allowed']=validation['run_allowed']
        rows.append(entry)
    report={'version':VERSION,'mode':args.mode,'freeze_sha256':sha((args.out/'freeze.json').read_bytes()),'validation':validation,'cases':rows,
        'new_model_requests':0,'token_preparation_requests':0,'source_network_requests':0}
    if args.mode=='run':report.update(metrics=summarize(rows),paired_robustness=paired(rows))
    # Verify exactly the supplied inputs, not the entire workspace.
    need(digest(args.document,POLICY['max_extract_result_bytes']*4)==source['record_sha256']
         and digest(args.pdf,POLICY['max_file_bytes'])==source['document_sha256']
         and digest(args.questions,1000000)==validation['question_set_sha256'],'evaluation_input_changed')
    (args.out/'report.json').write_bytes(canonical(report))
    fields=['id','family_id','variant','category','status','question','answerability','run_allowed'] if args.mode=='validate' else [
        'id','family_id','variant','category','status','question','answerability','selected_passage_count','distinct_page_count','selected_character_total','retrieval_seconds',
        'assessment_domain','assessable','expected_page_hit','requirements_covered','requirements_total','all_components_covered','exclusion']
    with (args.out/'cases.csv').open('x',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for row in rows:
            flat={k:row.get(k) for k in fields}
            if 'coverage' in row:flat.update(assessment_domain=row['coverage']['domain'],**{k:row['coverage'][k] for k in fields if k in row['coverage']})
            for k,v in flat.items():
                if isinstance(v,str) and v.startswith(('=','+','-','@')):flat[k]="'"+v
            writer.writerow(flat)
    return report


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('validate','run'))
    parser.add_argument('--document',type=Path,required=True,help='Existing saved document.json, read only')
    parser.add_argument('--pdf',type=Path,required=True,help='Exact matching source bytes, never a similarly named substitute')
    parser.add_argument('--questions',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True,help='Fresh output directory; never overwritten')
    parser.add_argument('--historical-run',action='append',default=[],metavar='CASE_ID=RUN_DIRECTORY')
    args=parser.parse_args(argv)
    try:
        report=evaluate(args)
        print(json.dumps({'mode':args.mode,'valid':True,'run_allowed':report['validation']['run_allowed'],
            'cases':len(report['cases']),'new_model_requests':0}));return 0
    except (Failure,OSError,KeyError,TypeError,ValueError,IndexError,RecursionError,AttributeError) as exc:
        print(json.dumps({'error':str(exc) if isinstance(exc,Failure) else 'evaluation_invalid_input_or_io'}),file=sys.stderr);return 2


if __name__=='__main__':raise SystemExit(main())
