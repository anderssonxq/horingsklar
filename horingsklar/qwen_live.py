"""Task001 single live attempt, retained failures and offline replay.

Attempt journal v2 and real envelope v2 extend, rather than relabel, mock v1.
No retry/reset exists. All network operations belong to the private loopback
runtime; no downloader or external inference is part of this module.
"""
import json
import math
import os
import queue
import threading
import time
import uuid
from datetime import datetime,timezone
from pathlib import Path

from . import v2
from .admission import admit,require
from .common import (Failure,MAX_ARTIFACT_BYTES,PROJECT_ROOT,StopControl,canonical,
    code_fingerprint,read_json,reference_clock,sha)
from .model_dev import CLOCK,REAL_METHOD,SETTINGS,adapt,load_input,output_schema,prompt
from .model_attempt import validate_tokens
from .qwen_runtime import Runtime,decode
from .v2_io import write_artifact

FIXTURE_SHA='c5db9acda5dbea3d150fb380989f65dd7ffb81edebeaf44e99a505d2d5858251'


class LiveJournal:
    def __init__(self,path):self.path=path;self.owner=None

    def reserve(self,binding,frozen_sha,evidence):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        record={'schema_version':2,'kind':'LOCAL_MODEL_DEVELOPMENT','owner':uuid.uuid4().hex,
            'state':'reserved','binding':binding,'frozen_manifest_sha256':frozen_sha,
            'evidence':evidence,'requests_reserved':1,'requests_sent':0,'requests_completed':0,
            'send_intent':False,'budget_consumed_or_locked':True,'verdict':None}
        try:
            with self.path.open('xb') as f:f.write(canonical(record));f.flush();os.fsync(f.fileno())
        except FileExistsError as exc:raise Failure('attempt_budget_already_recorded') from exc
        self.owner=record['owner'];return record

    def update(self,state,**fields):
        current=read_json(self.path)
        require(current['owner']==self.owner and self.owner is not None,'attempt_owner_mismatch')
        allowed={'reserved':('send_intent','stopped_before_send'),
                 'send_intent':('response_received','unknown'),
                 'response_received':('accepted','rejected')}
        require(state in allowed.get(current['state'],()),'live_attempt_transition')
        require(not set(fields)&{'schema_version','kind','owner','binding','frozen_manifest_sha256','evidence'},'live_attempt_identity')
        current.update(fields,state=state)
        temp=self.path.with_name(self.path.name+'.'+uuid.uuid4().hex+'.tmp')
        with temp.open('xb') as f:f.write(canonical(current));f.flush();os.fsync(f.fileno())
        os.replace(temp,self.path)
        return current


def budget_audit(root):
    """Inspect real-attempt evidence, including malformed unknown records.

    Missing evidence grants no new budget. The user-authorized original first
    attempt may proceed only when the preserved local evidence is consistent.
    """
    paths=set()
    for directory in ('task-state','runs','evidence'):
        base=root/directory
        if base.exists():paths.update(base.rglob('*attempt*.json'))
    rows=[]
    for path in sorted(paths):
        try:
            data=read_json(path,MAX_ARTIFACT_BYTES)
            if data.get('kind')=='MOCK_TEST':continue
            row={'path':path.relative_to(root).as_posix(),'state':data.get('state','unknown'),'blocking':True}
        except (Failure,OSError,AttributeError,ValueError):
            row={'path':path.relative_to(root).as_posix(),'state':'unknown','blocking':True}
        rows.append(row)
    record=root/'task-state/task001/attempt.json'
    if record.is_symlink() and not any(r['path']=='task-state/task001/attempt.json' for r in rows):
        rows.append({'path':'task-state/task001/attempt.json','state':'unknown','blocking':True})
    return {'original_single_request_limit':1,'prior_real_or_uncertain_records':rows,
            'consistent_with_reported_no_prior_real_request':not rows,
            'missing_evidence_resets_budget':False}


def supervised(call,seconds,stop,backend):
    """External deadline; close transport/job and join the owned worker on failure."""
    stop.check();results=queue.Queue(maxsize=1)
    def worker():
        try:stop.check();results.put((True,call()))
        except BaseException as exc:results.put((False,exc))
    thread=threading.Thread(target=worker,daemon=True);started=time.monotonic();thread.start()
    try:
        while True:
            stop.check()
            require(time.monotonic()-started<seconds,'runtime_deadline_exceeded')
            try:ok,value=results.get(timeout=.025)
            except queue.Empty:continue
            thread.join(1);stop.check()
            require(time.monotonic()-started<seconds,'runtime_deadline_exceeded')
            if not ok:raise value
            return value
    except BaseException:
        cleanup_error=None
        try:backend.close()
        except (Failure,OSError) as exc:cleanup_error=exc
        thread.join(5)
        if thread.is_alive():raise Failure('runtime_worker_cleanup_incomplete')
        if cleanup_error:raise Failure('runtime_cleanup_failed') from cleanup_error
        raise


def live_messages(packet,book,schema):
    messages=prompt(packet,book,schema)
    # Whitespace-only lossless compaction before any generation; no answer choices.
    pretty=canonical(schema).decode()
    require(messages[0]['content'].endswith(pretty),'prompt_schema_suffix')
    messages[0]['content']=messages[0]['content'][:-len(pretty)]+json.dumps(schema,separators=(',',':'))
    messages[1]['content']=json.dumps(json.loads(messages[1]['content']),ensure_ascii=False,separators=(',',':'))
    return messages


def observe_response(response):
    """Keep available runtime values BEFORE applying acceptance requirements."""
    if not isinstance(response,dict):return {'runtime_response_object':False}
    return {k:response.get(k) for k in ('tokens_evaluated','tokens_predicted','tokens',
        'stop_type','truncated','timings','generation_settings','tokens_cached','stopping_word')}


def validate_live_response(response,tokens):
    """Legacy Task001/v2 predicate; retained for historical dispatch and mocks.

    New OFFLINE native-v3 correction lives in native_response.py. This frozen
    predicate is not silently redefined and grants no new generation budget.
    """
    require(isinstance(response,dict),'runtime_response_object')
    raw=response.get('content')
    require(isinstance(raw,str) and raw.isascii(),'model_payload_bound_or_ascii')
    require(response.get('stop_type')=='eos' and response.get('truncated') is False,'generation_incomplete')
    require(type(response.get('tokens_evaluated')) is int and response['tokens_evaluated']==len(tokens),'prompt_accounting_mismatch')
    count=response.get('tokens_predicted');ids=response.get('tokens')
    require(type(count) is int and 0<count<=2048 and len(tokens)+count<=8192,'generation_token_budget')
    require(isinstance(ids,list) and all(type(i) is int and i>=0 for i in ids),'generation_token_ids')
    # Some server paths omit the terminal EOS from returned content tokens.
    # Independently enforce BOTH bounds and retain both counts; never infer usage.
    require(len(ids)<=count<=len(ids)+1,'generation_accounting_mismatch')
    timing=response.get('timings',{})
    if 'predicted_n' in timing:require(timing['predicted_n']==count,'generation_accounting_mismatch')
    require(response.get('tokens_cached')==0,'unexpected_prompt_cache_reuse')
    settings=response.get('generation_settings',{});params=settings.get('params',settings)
    require(params.get('seed')==42 and math.isclose(params.get('temperature',0),.2,abs_tol=1e-6)
            and params.get('n_predict')==2048 and params.get('samplers')==['temperature'],'runtime_sampling_mismatch')
    require(settings.get('n_ctx')==8192,'runtime_response_context')
    return raw.encode('ascii')


def real_envelope(packet,book,payload,record,response_sha):
    require(record['schema_version']==2 and record['kind']=='LOCAL_MODEL_DEVELOPMENT'
            and record['state']=='accepted' and record['requests_sent']==record['requests_completed']==1,
            'real_attempt_not_accepted')
    require(record['binding']==book['binding'] and record['payload_sha256']==sha(payload)
            and record['response_sha256']==response_sha,'real_attempt_binding')
    proposal=adapt(payload,book,REAL_METHOD)
    result=v2.resolve(book,proposal,reference_clock(CLOCK),version=3,methods=(REAL_METHOD,),model_calls=1)
    return {'schema_version':2,'type':'qwen-development-envelope','method':REAL_METHOD,
        'evidence_class':'LOCAL_MODEL_DEVELOPMENT','engine_sha256':code_fingerprint(),
        'proposal':proposal,'proposal_sha256':sha(canonical(proposal)),'result':result,
        'payload_sha256':sha(payload),'response_sha256':response_sha,
        'attempt_sha256':sha(canonical(record)),'attempt_path':'attempt.json',
        'frozen_manifest_sha256':record['frozen_manifest_sha256'],
        'adapter_constants':['schema_version','method','binding'],
        'historical_completion_requests':1,'new_replay_requests':0,
        'card':'**SYNTHETIC – én lokal utviklingsobservasjon. Ikke evaluering.**\n\n'+v2.render(
            packet,book,result,artifact_links='[Pakke](packet.json) · [Evidens](ledger.json) · [Forslag/resultat](envelope.json) · [Forsøk](attempt.json)')}


def execute(out,generate=False,root=PROJECT_ROOT,stop=None,backend_factory=Runtime,limits=SETTINGS):
    """Setup-only unless explicitly invoked with --generate. Never retries."""
    root=root.resolve();out=out.resolve()
    require(out.is_relative_to(root) and out!=root,'live_evidence_requires_project_directory')
    stop=stop or StopControl();stop.check();out.mkdir(parents=True,exist_ok=False)
    backend=backend_factory(root,out);journal=LiveJournal(root/'task-state/task001/attempt.json')
    record=None;send_intent=False;received=False;failure=None;payload=None;started=time.monotonic()
    report={'schema_version':2,'type':'task001-real-runtime-outcome','status':'setup_blocked',
        'failure_code':None,'new_requests_reserved':0,'new_requests_sent':0,'new_requests_completed':0,
        'actual_prompt_tokens':None,'actual_generation_tokens':None,'startup_seconds':None,
        'generation_seconds':None,'stop_reason':None,'truncated':None,'replay_new_calls':None,
        'engine_sha256':code_fingerprint(),'evidence_class':'SYNTHETIC_DEVELOPMENT'}
    try:
        audit=budget_audit(root);write_artifact(out/'budget-audit.json',audit)
        require(audit['consistent_with_reported_no_prior_real_request'],'prior_attempt_record_blocks_request')
        require(sha((root/'fixtures/v2/alternative.json').read_bytes())==FIXTURE_SHA,'development_fixture_changed')
        packet,book,clock=load_input(root);schema=output_schema(book);messages=live_messages(packet,book,schema)
        for name,value in [('packet.json',packet),('ledger.json',book),('output-schema.json',schema),
            ('messages.json',messages),('settings.json',SETTINGS)]:write_artifact(out/name,value)
        tokens=supervised(lambda:backend.prepare(messages,schema,stop),limits['startup_seconds'],stop,backend)
        validate_tokens(tokens);stop.check()
        report.update(actual_prompt_tokens=len(tokens),startup_seconds=time.monotonic()-started)
        write_artifact(out/'freeze-context.json',{'schema_version':2,'method':REAL_METHOD,
            'engine_sha256':code_fingerprint(),'fixture_sha256':FIXTURE_SHA,'binding':book['binding'],
            'recorded_before_send':datetime.now(timezone.utc).isoformat(),
            'candidate_count':len(book['candidates']),'decoding':'json_schema',
            'prompt_mapping':'lossless source plus Unicode offsets; compact JSON whitespace',
            'settings_sha256':sha(canonical(SETTINGS))})
        frozen={p.name:sha(p.read_bytes()) for p in sorted(out.iterdir())
                if p.is_file() and p.name not in ('server.stdout.txt','server.stderr.txt')}
        write_artifact(out/'frozen-manifest.json',frozen)
        frozen_sha=sha(canonical(frozen))
        if not generate:
            report['status']='runtime_ready_no_request';return out,report
        stop.check()
        record=journal.reserve(book['binding'],frozen_sha,str(out.relative_to(root)))
        report['new_requests_reserved']=1
        stop.check()
        record=journal.update('send_intent',send_intent=True,requests_sent=None)
        send_intent=True;report['new_requests_sent']=None
        generation_start=time.monotonic()
        raw=supervised(backend.complete_once,limits['generation_seconds'],stop,backend)
        report['generation_seconds']=time.monotonic()-generation_start
        # Preserve the transport bytes even for invalid JSON, limits, bad IDs etc.
        if not (out/'raw-response.bin').exists():write_artifact(out/'raw-response.bin',raw,raw=True)
        require((out/'raw-response.bin').read_bytes()==raw,'runtime_response_capture_mismatch')
        received=True;report.update(new_requests_sent=1,new_requests_completed=1)
        record=journal.update('response_received',requests_sent=1,requests_completed=1,
            response_sha256=sha(raw),generation_seconds=report['generation_seconds'])
        response=decode(raw)
        observed=observe_response(response);write_artifact(out/'observed-response.json',observed)
        report.update(actual_generation_tokens=observed.get('tokens_predicted'),stop_reason=observed.get('stop_type'),
                      truncated=observed.get('truncated'))
        payload=validate_live_response(response,tokens)
        write_artifact(out/'model-payload.bin',payload,raw=True)
        adapt(payload,book,REAL_METHOD)  # independent strict validation, no repair
        stop.check()
        report['status']='proposal_validated_pending_cleanup'
    except (Failure,OSError,ValueError,KeyError,TypeError,RecursionError) as exc:
        failure=str(exc) if isinstance(exc,Failure) else 'runtime_or_evidence_error'
        report.update(status='unsuccessful_attempt' if send_intent else 'setup_blocked',failure_code=failure)
        if send_intent and report['generation_seconds'] is None:report['generation_seconds']=time.monotonic()-generation_start
        if record and record['state'] in ('reserved','send_intent','response_received'):
            state='rejected' if received else 'unknown' if send_intent else 'stopped_before_send'
            record=journal.update(state,verdict=failure)
    finally:
        try:backend.close()
        except (Failure,OSError) as exc:
            report['cleanup_failure_code']=str(exc) if isinstance(exc,Failure) else 'runtime_cleanup_error'
            if failure is None:
                failure=report['cleanup_failure_code']
                report.update(status='unsuccessful_attempt' if send_intent else 'setup_blocked',failure_code=failure)
            if record and record['state']=='response_received':record=journal.update('rejected',verdict=failure)
        # A stop/timeout may occur after bytes arrived but before supervised()
        # returns. Keep any decodable usage even on that path, without accepting it.
        response_path=out/'raw-response.bin'
        if response_path.is_file() and response_path.stat().st_size<=MAX_ARTIFACT_BYTES:
            try:
                available=observe_response(decode(response_path.read_bytes()))
                write_artifact(out/'observed-response.json',available)
                report.update(actual_generation_tokens=available.get('tokens_predicted'),
                    stop_reason=available.get('stop_type'),truncated=available.get('truncated'))
            except (Failure,OSError,ValueError,TypeError):pass
        if payload is not None and report['status']=='proposal_validated_pending_cleanup' and failure is None:
            try:
                require(all(p.stat().st_size<=MAX_ARTIFACT_BYTES for p in out.iterdir() if p.is_file()),
                        'live_artifact_byte_limit')
                # No successful card/envelope is persisted until owned cleanup passes.
                record=journal.update('accepted',verdict='proposal_accepted',payload_sha256=sha(payload),
                    prompt_tokens=len(tokens),generation_tokens=report['actual_generation_tokens'],
                    stop_reason=report['stop_reason'],truncated=False)
                envelope=real_envelope(packet,book,payload,record,sha(raw))
                write_artifact(out/'envelope.json',envelope)
                write_artifact(out/'card.md',envelope['card'].encode(),raw=True)
                report['status']='proposal_accepted'
            except (Failure,OSError,ValueError,KeyError,TypeError) as exc:
                failure=str(exc) if isinstance(exc,Failure) else 'accepted_artifact_retention_failed'
                report.update(status='unsuccessful_attempt',failure_code=failure,artifact_failure_code=failure)
        if record:write_artifact(out/'attempt.json',record)
        # On budget failure retain the measured tokenizer count despite no request.
        if report['actual_prompt_tokens'] is None and (out/'prompt-tokens.json').exists():
            report['actual_prompt_tokens']=read_json(out/'prompt-tokens.json',MAX_ARTIFACT_BYTES)['actual_count']
        report['elapsed_seconds']=time.monotonic()-started
        write_artifact(out/'outcome.json',report)
        write_artifact(out/'manifest.json',{p.name:sha(p.read_bytes()) for p in sorted(out.iterdir()) if p.is_file() and p.name!='manifest.json'})
    return out,report


def replay_real(directory,stop=None):
    stop=stop or StopControl();stop.check()
    manifest=read_json(directory/'manifest.json',MAX_ARTIFACT_BYTES)
    require(isinstance(manifest,dict) and all(isinstance(k,str) and k not in ('.','..') and ':' not in k and '/' not in k and '\\' not in k for k in manifest),'live_manifest_names')
    require({p.name for p in directory.iterdir()}==set(manifest)|{'manifest.json'},'live_artifact_set')
    for name,digest in manifest.items():
        stop.check();p=directory/name
        require(p.is_file() and not p.is_symlink() and p.stat().st_size<=MAX_ARTIFACT_BYTES,'live_artifact_bound')
        require(sha(p.read_bytes())==digest,'live_artifact_digest')
    outcome=read_json(directory/'outcome.json')
    require(outcome['status']=='proposal_accepted','real_attempt_not_accepted')
    frozen=read_json(directory/'frozen-manifest.json',MAX_ARTIFACT_BYTES)
    for name,digest in frozen.items():require(manifest.get(name)==digest,'live_frozen_artifact_changed')
    record=read_json(directory/'attempt.json')
    require(sha(canonical(frozen))==record['frozen_manifest_sha256'],'live_freeze_binding')
    packet=admit(read_json(directory/'packet.json'),reference_clock(CLOCK));book=v2.ledger(packet,reference_clock(CLOCK))
    require(canonical(book)==(directory/'ledger.json').read_bytes(),'live_ledger_changed')
    tokens=read_json(directory/'prompt-tokens.json',MAX_ARTIFACT_BYTES)['tokens'];validate_tokens(tokens)
    raw=(directory/'raw-response.bin').read_bytes();payload=validate_live_response(decode(raw),tokens)
    require(payload==(directory/'model-payload.bin').read_bytes(),'live_payload_changed')
    envelope=real_envelope(packet,book,payload,record,sha(raw))
    require(canonical(envelope)==(directory/'envelope.json').read_bytes(),'live_envelope_changed')
    require(envelope['card'].encode()==(directory/'card.md').read_bytes(),'live_card_changed')
    return {'verified':True,'historical_completion_requests':1,'new_model_calls':0,
            'semantic_correctness_proven':False,'evidence_class':'LOCAL_MODEL_DEVELOPMENT'}
