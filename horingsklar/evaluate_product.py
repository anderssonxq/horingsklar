"""Frozen synthetic current-product cases. Default is NON-GENERATING; --live opts in."""
import argparse
from collections import Counter
import hashlib
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import threading
import time
import urllib.request
from unittest.mock import patch
from . import v2
from .common import PROJECT_ROOT,Failure,canonical,reference_clock,sha,code_fingerprint
from .product import ProductService,RequestStop
from .product_runtime import LocalModel,wait_for,validate_response
from .product_selection import packet_from_form,selection_evidence
from .pdf_document import admit_pdf,review_spec,retrieve,verify_quote
from .pdf_answer import answer as pdf_answer

MANIFEST=PROJECT_ROOT/'evaluation/current-product-cases.json'


def input_hash(value):return sha(json.dumps(value,sort_keys=True,ensure_ascii=False).encode())


def identity():
    # Identifies an actual source export even when no .git directory exists.
    files=[*PROJECT_ROOT.joinpath('horingsklar').glob('*.py'),*PROJECT_ROOT.joinpath('scripts').glob('*.py'),
        *PROJECT_ROOT.joinpath('scripts').glob('*.ps1'),*PROJECT_ROOT.joinpath('config').glob('*.json'),
        PROJECT_ROOT/'start-horingsklar.cmd',PROJECT_ROOT/'requirements.txt',MANIFEST]
    hashes={p.relative_to(PROJECT_ROOT).as_posix():sha(p.read_bytes()) for p in sorted(files)}
    git={'available':False}
    try:
        top=subprocess.check_output(['git','-C',str(PROJECT_ROOT),'rev-parse','--show-toplevel'],stderr=subprocess.DEVNULL,text=True).strip()
        if Path(top).resolve()==PROJECT_ROOT.resolve():
            git={'available':True,'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=PROJECT_ROOT,text=True).strip(),
                'dirty':bool(subprocess.check_output(['git','status','--porcelain'],cwd=PROJECT_ROOT))}
    except (OSError,subprocess.CalledProcessError):pass
    return {'source_tree_sha256':sha(canonical(hashes)),'files':hashes,'git':git,'engine_sha256':code_fingerprint(),
        'model_config':json.loads((PROJECT_ROOT/'config/prototype-model.json').read_bytes()),
        'pdf_config':json.loads((PROJECT_ROOT/'config/pdf-product-policy.json').read_bytes())}


class ObservedModel(LocalModel):
    def __init__(self,*args,**kwargs):super().__init__(*args,**kwargs);self.dispatches=0;self.entered=threading.Event()
    def complete(self,request,out):
        self.dispatches+=1;self.entered.set();return super().complete(request,out)


class ScriptedDependency:
    """Test-owned simulated responses/failures, never labelled Qwen output."""
    name='SIMULATED dependency control'
    def __init__(self,book=None,fault=None):
        self.book=book;self.fault=fault;self.calls=0;self.entered=threading.Event();self.closed=threading.Event()
        self.info={'mode':'SIMULATED'};self.process=None
    def start(self,*_):pass
    def status(self):return {'loaded':False,'state':'not_loaded'}
    def close(self):self.closed.set()
    def prepare(self,chat,schema,stop,out):
        self.chat=chat;self.schema=schema;self.properties={'total_slots':1,'default_generation_settings':{'n_ctx':8192}}
        (out/'slots.json').write_bytes(canonical([{'id':0,'n_ctx':8192,'is_processing':False}]))
        return {'prompt':[1,2,3],'id_slot':0,'n_predict':2048,'seed':42,'temperature':.2,'samplers':['temperature'],'cache_prompt':False}
    def complete(self,request,out):
        self.calls+=1;self.entered.set();stage='summary' if 'sentences' in self.schema['properties'] else 'facts'
        if self.fault=='cancel':self.closed.wait(3);raise Failure('runtime_transport_closed')
        if self.fault=='fault-facts-outage':raise Failure('runtime_connection_error')
        if stage=='summary' and self.fault=='fault-summary-timeout':self.closed.wait(3);raise Failure('runtime_transport_closed')
        if self.fault=='fault-'+stage+'-malformed':content='{not JSON'
        elif stage=='summary':content=json.dumps({'sentences':['Forslaget gir lengre åpningstid og flere møteplasser.']})
        else:
            eligible=selection_evidence(self.book);cs=self.book['candidates']
            def role(c):
                # Explicit synthetic dependency fixture decisions, not a model.
                if c['value']['date']['value']=='2026-12-18':return 'deadline'
                if c['value']['date']['value']=='2026-12-02':return 'meeting'
                return c['hint'] if c['hint'] in ('deadline','meeting','publication','webinar') else 'unresolved'
            value={'temporal':{c['id']:{'role':role(c),'reason':None} for c in cs if c['kind']=='date'},
                'audience':sorted(eligible['audience'])[:1],'event_audience':sorted(eligible['event_audience'])[:1],
                'case_reference':[c['id'] for c in cs if c['kind']=='reference' and c['hint']=='current'][:1],
                'subject':None,'summary_passages':eligible['summary'][:1],'feedback_passages':[],
                'submission_passages':eligible['submission'][:1],'conversation_passages':[]}
            content=json.dumps(value)
        response={'content':content,'tokens_predicted':2,'tokens_evaluated':3,'tokens':[1,2],'tokens_cached':4,
            'timings':{'cache_n':0,'prompt_n':3,'predicted_n':2},'stop':True,'stop_type':'eos','truncated':False,'id_slot':0,
            'generation_settings':{'seed':42,'n_predict':2048,'temperature':.2,'samplers':['temperature']}}
        (out/'raw-response.bin').write_bytes(canonical(response));return response


def trace(folder):
    """Shareable synthetic request/result detail, without runtime paths or keys."""
    result={}
    for name in ('packet.json','ledger.json','decision.json','retrieval.json','question.json','context-fit.json',
            'field-assessment.json','stage.json','summary/stage.json','payload.bin','summary/payload.bin',
            'messages.json','summary/messages.json','result.json'):
        p=folder/name
        if p.is_file():
            try:result[name]=json.loads(p.read_bytes())
            except (ValueError,UnicodeError):result[name]={'malformed_utf8_payload':p.read_bytes().decode('utf-8',errors='replace')}
    result['native_accounting']={}
    for prefix in ('','summary/','pdf_answer/'):
        for name in ('payload.bin','messages.json','stage.json'):
            p=folder/prefix/name
            if prefix and p.is_file():
                try:result[prefix+name]=json.loads(p.read_bytes())
                except ValueError:result[prefix+name]={'malformed_payload':True}
        p=folder/prefix/'response.json'
        if p.is_file():
            r=json.loads(p.read_bytes());result['native_accounting'][prefix or 'facts']={k:r[k] for k in ('content','tokens_predicted','tokens_evaluated','stop','stop_type','truncated','timings') if k in r}
        p=folder/prefix/'request.json'
        if p.is_file():
            req=json.loads(p.read_bytes());result['native_accounting'].setdefault(prefix or 'facts',{}).update(
                formatted_input_tokens=len(req['prompt']),output_token_limit=req['n_predict'])
    return result


def classify(case,value,document=None):
    meta=value['metadata'];r=value['result'];expected=case['expected'];checks={}
    if expected.get('status')=='failed':
        checks={'correct_code':meta.get('failure_code')==expected['failure_code'],'no_completion':meta['model_calls']==0}
        return ('correct_rejection' if all(checks.values()) else 'execution_failure'),checks
    if meta['status']!='saved' or r is None:return 'execution_failure',{'failure_code':meta.get('failure_code')}
    if case['kind']=='pdf':
        checks['citation_binding']=all(verify_quote(document,next(p for p in document['passages'] if p['id']==c['id']))==c for c in r['citations'])
        if r['insufficient_support']:
            return ('justified_insufficient_support' if expected.get('insufficient') else 'avoidable_abstention'),checks
        if expected.get('insufficient'):return 'wrong_answer',{'unexpected_substantive_answer':True,**checks}
        text=' '.join(p['text'] for p in r['points'])
        checks.update({pattern:bool(re.search(pattern,text,re.I)) for pattern in expected['answer_patterns']})
        checks['required_pages']=set(expected['pages'])<={c['page'] for c in r['citations']}
        # Separate conservative source qualification checks from citation validity.
        if case['id']=='pdf-under16':checks['workshop_scope']=bool(re.search(r'verksted',text,re.I));checks['no_drop_in']=bool(re.search(r'(?:ikke|ingen).{0,35}drop.in',text,re.I))
        return ('correct_answer_provisional' if all(checks.values()) else 'wrong_answer'),checks
    checks['deadline']=r['deadline']['date']['value']==expected['deadline']
    checks['time']=r['deadline']['time']['value']==expected.get('time')
    checks['case_reference']=r['case_reference']['value']==expected['case_reference']
    if 'deadline_reason' in expected:checks['missing_year_preserved']=expected['deadline_reason'] in r['deadline']['date']['reasons']
    if 'event_date' in expected:checks['event']=expected['event_date'] in [e['date']['value'] for e in r['events']]
    if expected.get('separate_audiences'):
        respondents=r['audience']['value'] or '';events=' '.join(x.get('wording',x.get('text','')) for x in r['event_audience'])
        checks['respondents']=all(x.casefold() in respondents.casefold() for x in expected['respondent_contains'])
        checks['event_audience']=all(x.casefold() in events.casefold() for x in expected['event_audience_contains'])
        checks['different_evidence']=not set(r['audience']['evidence'])&{x['evidence'] for x in r['event_audience']}
    if expected.get('summary_required'):checks['model_summary']=r.get('summary_status')=='model_summary'
    return ('correct_answer_provisional' if all(checks.values()) else 'wrong_answer'),checks


def case_record(case,value,document=None):
    verdict,checks=classify(case,value,document)
    meta=value['metadata'];record={'id':case['id'],'input_sha256':case['input_sha256'],'expected':case['expected'],
        'classification':verdict,'provisional_agent_judgment':True,'checks':checks,
        'metadata':{k:v for k,v in meta.items() if k not in ('model','engine_sha256')},'trace':trace(Path(value['directory'])),
        'run_directory':Path(value['directory']).relative_to(PROJECT_ROOT).as_posix()}
    if case['kind']=='notice' and value['result']:
        packet=record['trace']['packet.json'];book=record['trace']['ledger.json'];source=packet['sources'][0]
        record['checks']['source_span_binding']=all(source['text'][c['start']:c['end']]==c['quote'] and c['source_sha256']==source['text_sha256'] for c in book['candidates'])
        record['checks']['result_binding']=value['result']['binding']==book['binding']
        if not all(record['checks'][key] for key in ('source_span_binding','result_binding')):
            record['classification']='execution_failure'
            record['binding_failure_code']='evaluation_binding_failed'
        record['ui']={'card_html_sha256':sha(value['card_html'].encode()),'summary_status':value['result'].get('summary_status'),
            'saved_render_available':bool(value['card_html'])}
    if meta.get('model'):record['backend']={k:meta['model'].get(k) for k in ('mode','device','startup_fallbacks')}
    if document:
        rows=record['trace'].get('retrieval.json',{}).get('passages',[])
        record['retrieved_pages']=[p['page'] for p in rows]
        record['expected_page_coverage']=set(case['expected'].get('pages',[]))<={p['page'] for p in rows}
    return record


def dependency_case(case,normal,clock,root):
    packet=packet_from_form(normal,reference_clock(clock));book=v2.ledger(packet,reference_clock(clock))
    model=ScriptedDependency(book,case['id']);service=ProductService(root,model,True)
    # Compress only the test-owned 600-second completion wait. Same wait_for
    # cancellation/cleanup implementation, not a real network/model timeout.
    def bounded(call,seconds,stop,cancel):return wait_for(call,.05 if seconds==600 else seconds,stop,cancel)
    with patch('horingsklar.product.wait_for',bounded):value=service.analyse(normal,clock)
    meta=value['metadata'];r=value['result'];summary=case['stage']=='summary'
    passed=(meta['status']=='saved' and r['deadline']['date']['value']=='2026-12-18' and r['summary_status']=='source_excerpt'
        and bool(r.get('summary_failure_code')) and 'Kildeutdrag' in value['card_html']) if summary else meta['status']=='failed'
    expected_calls=2 if summary else 1;passed=passed and model.calls==expected_calls
    record={'id':case['id'],'input_sha256':case['input_sha256'],'mode':'simulated_dependency','classification':'fault_propagated' if passed else 'fault_control_failed',
        'actual_model_requests':0,'simulated_dispatches':model.calls,'metadata':{k:v for k,v in meta.items() if k!='model'},
        'valid_facts_survive':bool(r),'summary_label':r.get('summary_status') if r else None,'retry_observed':model.calls>expected_calls,
        'timeout_note':'Test-owned completion deadline compressed to 0.05s; not real network evidence.','trace':trace(Path(value['directory']))}
    service.close();return record


def bounds_case(model,root,live=False):
    root.mkdir(parents=True)
    if live:
        def chat(n):return [{'role':'user','content':' test'*n}]
        def count(n):
            from .qwen_runtime import decode
            full=decode(model.client.request('POST','/apply-template',{'messages':chat(n),'chat_template_kwargs':{'enable_thinking':False},'enable_thinking':False}))['prompt']
            return len(decode(model.client.request('POST','/tokenize',{'content':full,'add_special':True,'parse_special':True,'with_pieces':False}))['tokens'])
        lo,hi=0,6200
        while lo<hi:
            mid=(lo+hi+1)//2
            if count(mid)<=6144:lo=mid
            else:hi=mid-1
        accepted=count(lo);rejected=count(lo+1)
        assert accepted==6144 and rejected==6145,(accepted,rejected)
        stop=RequestStop(root=PROJECT_ROOT);(root/'accepted').mkdir()
        request=model.prepare(chat(lo),{},stop,root/'accepted')
        try:model.prepare(chat(lo+1),{},stop,root)
        except Failure as exc:code=str(exc)
        else:code=None
    else:
        # A synthetic transport exercises the exact production preparation guard.
        class Transport:
            n=6144
            def request(self,method,path,payload=None):
                if path=='/slots':value=[{'id':0,'n_ctx':8192,'is_processing':False}]
                elif path=='/apply-template':value={'prompt':'control<think>\n\n</think>\n\n'}
                elif path=='/tokenize':value={'tokens':[1]*self.n}
                else:value={'content':'control<think>\n\n</think>\n\n'}
                return canonical(value)
        transport=Transport();probe=LocalModel();probe.client=transport;probe.properties={'total_slots':1,'default_generation_settings':{'n_ctx':8192}}
        request=probe.prepare([],{},RequestStop(root=root),root);accepted=len(request['prompt']);transport.n=6145;rejected=6145
        try:probe.prepare([],{},RequestStop(root=root),root)
        except Failure as exc:code=str(exc)
        probe.client=None;probe.close()
    request={**request,'prompt':[1]*6144}
    response={'tokens_predicted':2049,'timings':{}}
    try:validate_response(response,request,{'total_slots':1,'default_generation_settings':{'n_ctx':8192}},[{'id':0,'n_ctx':8192,'is_processing':False}])
    except Failure as exc:output_code=str(exc)
    return {'id':'token-bounds','mode':'live_tokenization_no_completion' if live else 'simulated_transport',
        'actual_model_requests':0,'accepted_formatted_tokens':accepted,'rejected_formatted_tokens':rejected,'rejection_code':code,
        'n_predict':request['n_predict'],'context':8192,'synthetic_output_2049_rejection':output_code,
        'classification':'bounds_enforced' if (accepted,rejected,code,output_code)==(6144,6145,'notice_exceeds_model_context','generation_token_budget') else 'bounds_failed'}


def cancellation_case(service,document,case,live):
    from .product_web import Application,make_handler
    app=Application(service);server=ThreadingHTTPServer(('127.0.0.1',0),make_handler(app))
    threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)
    session='eval-cancellation';app.pdf.state(session)['document_id']=document['id'];app.pdf.documents[(session,document['id'])]=document
    model=service.model;model.entered.clear();before=getattr(model,'dispatches',getattr(model,'calls',0))
    def req(path,body=None):
        headers={'X-Horingsklar-Token':app.token,'X-Horingsklar-Session':session,'Content-Type':'application/json'}
        with urllib.request.urlopen(urllib.request.Request(base+path,data=canonical(body) if body is not None else None,headers=headers),timeout=15) as r:return json.load(r)
    try:
        body={'action_id':'frozen-cancellation-action','document_id':document['id'],'question':case['input']}
        job=req('/api/pdf/ask',body);duplicate=req('/api/pdf/ask',body)
        assert model.entered.wait(20),'Completion was never entered'
        processing=None
        if live:
            from .qwen_runtime import decode
            for _ in range(100):
                processing=decode(model.client.request('GET','/slots'))[0]['is_processing']
                if processing:break
                time.sleep(.01)
        for _ in range(3):req('/api/pdf/session')
        owned=model.process;started=time.monotonic();req('/api/cancel/'+job['id'],{})
        while time.monotonic()-started<8:
            job=req('/api/jobs/'+job['id'])
            if job['status']!='running':break
            time.sleep(.02)
        latency=round(time.monotonic()-started,3);value=app.jobs[job['id']]['answer']
        count=getattr(model,'dispatches',getattr(model,'calls',0))-before
        record={'id':case['id'],'input_sha256':case['input_sha256'],'mode':'live_owned_cancellation' if live else 'simulated_cancellation',
            'actual_model_dispatches':count if live else 0,'simulated_dispatches':count if not live else 0,
            'same_job_after_double_action':duplicate['id']==job['id'],'refresh_gets':3,'runtime_processing_observed':processing,
            'cancel_seconds':latency,'status':job['status'],'owned_cleanup_verified':getattr(owned,'cleanup_verified',None),
            'metadata':{k:v for k,v in value['metadata'].items() if k!='model'} if value else None}
        record['classification']='cancellation_preserved' if count==1 and job['status']=='cancelled' and latency<8 and duplicate['id']==job['id'] else 'cancellation_failed'
        if value:record['trace']=trace(Path(value['directory']))
        return record
    finally:server.shutdown();server.server_close()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--live',action='store_true')
    parser.add_argument('--out',type=Path,required=True);parser.add_argument('--backend',choices=('vulkan','cpu','auto'),default='vulkan')
    parser.add_argument('--device');parser.add_argument('--cases',nargs='+',help='Explicit same-input repair/control selection; never retries automatically')
    args=parser.parse_args();manifest=json.loads(MANIFEST.read_bytes());cases=[c for c in manifest['cases'] if not args.cases or c['id'] in args.cases]
    if args.cases and set(args.cases)!={c['id'] for c in cases}:parser.error('Unknown case ID')
    for c in cases:assert c['input_sha256']==input_hash(c['input'])
    args.out.mkdir(parents=True,exist_ok=False)
    report={'schema_version':1,'mode':'LIVE local model' if args.live else 'NON-GENERATING offline/simulated',
        'reference_clock':manifest['reference_clock'],'identity':identity(),'manifest_sha256':sha(MANIFEST.read_bytes()),
        'planned_cases':[c['id'] for c in cases],'planned_max_completions':sum(c['max_live_completions'] for c in cases) if args.live else 0,
        'judgments':'Agent-prepared provisional development judgments, not human gold. Quote validity is not semantic correctness.',
        'cases':[]}
    (args.out/'plan.json').write_bytes(canonical({k:v for k,v in report.items() if k!='cases'}))
    print(json.dumps({k:report[k] for k in ('mode','planned_cases','planned_max_completions','manifest_sha256')},ensure_ascii=False),flush=True)
    normal=next(c['input'] for c in manifest['cases'] if c['id']=='notice-normal');clock=manifest['reference_clock']
    require_pdf=any(c['kind'] in ('pdf','cancellation') for c in cases)
    pdf_bytes=(PROJECT_ROOT/manifest['pdf_fixture']).read_bytes() if require_pdf else None
    if require_pdf and sha(pdf_bytes)!=manifest['pdf_sha256']:raise Failure('evaluation_fixture_changed')
    doc=admit_pdf(pdf_bytes,'synthetic-library.pdf',review_spec({},synthetic=True),
        PROJECT_ROOT if args.live else args.out,RequestStop(root=PROJECT_ROOT)) if require_pdf else None
    model=ObservedModel(backend=args.backend,device=args.device) if args.live else None
    service=ProductService(PROJECT_ROOT,model,True) if args.live else None
    if service:report['development_journal_before']=service.allowance.used()
    try:
        for case in cases:
            case_out=args.out/case['id'];case_out.mkdir();(case_out/'intent.json').write_bytes(canonical({'id':case['id'],'input_sha256':case['input_sha256'],'live':args.live}))
            started=time.monotonic()
            if case['kind']=='simulated_dependency':record=dependency_case(case,normal,clock,case_out/'service')
            elif case['kind']=='bounds':
                if args.live:model.start(RequestStop(),lambda text:print(text,flush=True))
                record=bounds_case(model,case_out/'preparation',args.live)
            elif case['kind']=='cancellation':
                control_service=service if args.live else ProductService(case_out/'service',ScriptedDependency(fault='cancel'),True)
                record=cancellation_case(control_service,doc,case,args.live)
                if not args.live:control_service.close()
            elif args.live:
                value=service.analyse(case['input'],clock) if case['kind']=='notice' else pdf_answer(service,doc,case['input'],RequestStop())
                record=case_record(case,value,doc if case['kind']=='pdf' else None);record['mode']='live_local_model'
            elif case['kind']=='notice':
                try:
                    packet=packet_from_form(case['input'],reference_clock(clock));book=v2.ledger(packet,reference_clock(clock))
                    record={'id':case['id'],'mode':'offline_candidates_only','classification':'not_model_evaluated','candidate_count':len(book['candidates']),
                        'eligible_evidence':selection_evidence(book),'input_sha256':case['input_sha256'],'actual_model_requests':0}
                except Failure as exc:
                    record={'id':case['id'],'mode':'offline_admission','classification':'correct_rejection' if str(exc)==case['expected'].get('failure_code') else 'execution_failure',
                        'failure_code':str(exc),'input_sha256':case['input_sha256'],'actual_model_requests':0}
            else:
                rows=retrieve(doc,case['input']);record={'id':case['id'],'mode':'offline_retrieval_only','classification':'not_model_evaluated',
                    'input_sha256':case['input_sha256'],'actual_model_requests':0,'retrieval':rows,
                    'expected_page_coverage':set(case['expected'].get('pages',[]))<={r['page'] for r in rows},'citation_binding':all(verify_quote(doc,r) for r in rows)}
            record.setdefault('input_sha256',case['input_sha256']);record['wall_seconds']=round(time.monotonic()-started,3)
            (case_out/'observed.json').write_bytes(canonical(record));report['cases'].append(record)
            (args.out/'evaluation.json').write_bytes(canonical(report))
            print(case['id'],record['classification'],record['wall_seconds'],flush=True)
    finally:
        if service:service.close()
    report['classifications']=dict(Counter(c['classification'] for c in report['cases']))
    if service:report['development_journal_after']=service.allowance.used()
    report['real_completion_intents']=sum(c.get('metadata',{}).get('model_calls',0) for c in report['cases'] if c['mode'] in ('live_local_model','live_owned_cancellation'))
    (args.out/'evaluation.json').write_bytes(canonical(report))
    summary={k:v for k,v in report.items() if k not in ('cases','identity')}
    summary['cases']=[{k:v for k,v in c.items() if k in ('id','mode','classification','checks','metadata','wall_seconds','retrieved_pages','expected_page_coverage','cancel_seconds','same_job_after_double_action','simulated_dispatches','retry_observed','summary_label','valid_facts_survive','backend')} for c in report['cases']]
    (args.out/'summary.json').write_bytes(canonical(summary));print('Results:',args.out,flush=True)


if __name__=='__main__':main()
