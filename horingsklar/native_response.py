"""OFFLINE b12110 native /completion contract v3. No runtime or asset access.

Call only with hash/freeze-verified saved evidence (offline_reassessment.load_saved).
Task001's legacy v2 predicate remains available unchanged for historical dispatch.
"""
import math
from pathlib import PureWindowsPath

from .admission import require
from .common import Failure,MAX_ARTIFACT_BYTES,canonical

CONTRACT='llama-b12110-native-response-v3'
SOURCE_COMMIT='cd959bae99ff4bed22bef2604f45241c09bbb8c8'


def integer(value,low,high,code):
    require(type(value) is int and low<=value<=high,code)
    return value


def token_ids(value,maximum,code):
    require(isinstance(value,list) and 0<len(value)<=maximum,code)
    require(all(type(i) is int and 0<=i<2**31 for i in value),code)
    return value


def same_number(value,expected,code):
    require(type(value) in (int,float),'native_numeric_type')
    try:require(math.isfinite(value) and math.isclose(value,expected,rel_tol=0,abs_tol=1e-6),code)
    except OverflowError as exc:raise Failure(code) from exc


def validate_native_response(response,saved):
    """Return unchanged ASCII content and accounting; never validate/repair roles."""
    try:return _validate(response,saved)
    except (KeyError,TypeError,ValueError,OverflowError,RecursionError) as exc:
        raise Failure('native_response_shape') from exc


def _validate(r,s):
    require(isinstance(r,dict) and isinstance(s,dict),'native_response_shape')
    require(len(canonical(r))<=MAX_ARTIFACT_BYTES,'native_response_byte_limit')
    request=s['completion-request.json'];record=s['prompt-tokens.json']
    counted=token_ids(record['tokens'],6144,'native_counted_tokens')
    count=integer(record['actual_count'],1,6144,'native_prompt_count')
    require(count==len(counted),'native_prompt_count')
    require(token_ids(request['prompt'],6144,'native_request_tokens')==counted,'native_request_token_mismatch')
    tokenization=s['tokenization.json'];configuration=tokenization['request']
    require(all(configuration.get(k) is True for k in ('add_special','parse_special','with_pieces')),'native_tokenizer_configuration')
    rows=tokenization['response']['tokens']
    require(isinstance(rows,list),'native_tokenizer_configuration')
    require(token_ids([row['id'] for row in rows],6144,'native_tokenizer_tokens')==counted,'native_tokenizer_token_mismatch')
    full=s['formatted-prompt.json']['prompt']
    require(isinstance(full,str) and full.startswith('<|im_start|>system\n')
            and full.endswith('<|im_start|>assistant\n'),'native_formatted_prompt')
    require(configuration['content']==full==s['detokenized.json']['content']==r['prompt'],
            'native_formatted_prompt_mismatch')
    require(request['json_schema']==s['output-schema.json'],'native_schema_binding')
    assets=s['assets.json']['pins']
    require(assets['runtime']['source_commit']==SOURCE_COMMIT and assets['runtime']['build']=='b12110',
            'native_runtime_pin')
    require(tokenization['model_sha256']==assets['model']['sha256'],'native_model_binding')
    props=s['properties.json'];slots=s['slots.json'];ready=s['runtime-ready.json']
    require(isinstance(slots,list) and len(slots)==1,'native_slot_shape')
    require(integer(props['total_slots'],1,1,'native_slot_count')==1,'native_slot_count')
    slot=slots[0]
    sid=integer(slot['id'],0,0,'native_slot_identity')
    require(integer(request['id_slot'],0,0,'native_slot_identity')==sid
            ==integer(r['id_slot'],0,0,'native_slot_identity'),'native_slot_identity')
    ctx=integer(slot['n_ctx'],8192,8192,'native_context')
    require(integer(props['default_generation_settings']['n_ctx'],8192,8192,'native_context')==ctx
            ==integer(ready['context'],8192,8192,'native_context'),'native_context')
    require(slot['is_processing'] is False and slot['speculative'] is False,'native_slot_state')
    require(props['build_info']=='b12110-cd959bae9','native_runtime_build')
    argv=s['launch.json']['argv']
    require(isinstance(argv,list) and all(isinstance(x,str) for x in argv),'native_launch_shape')
    def flag(name):
        require(argv.count(name)==1,'native_launch_configuration')
        return argv[argv.index(name)+1]
    require(props['model_path']==flag('--model') and
            PureWindowsPath(props['model_path']).name==assets['model']['file'],'native_model_binding')
    for name,value in [('--ctx-size','8192'),('--parallel','1'),('--device','none'),('--gpu-layers','0'),
            ('--threads','8'),('--threads-batch','8'),('--host','127.0.0.1'),('--cache-ram','0'),('--cache-reuse','0')]:
        require(flag(name)==value,'native_launch_configuration')
    require(all(argv.count(x)==1 for x in ('--no-warmup','--no-cache-prompt','--no-cache-idle-slots',
                '--no-context-shift','--no-cont-batching')),'native_launch_configuration')
    require(all(ready.get(k) is True for k in ('schema_constrained','template_roundtrip',
                'assistant_prefix_verified','special_tokens_parsed')),'native_preparation_evidence')
    require(integer(ready['actual_prompt_tokens'],1,6144,'native_prompt_count')==count,'native_prompt_count')
    maximum=integer(request['n_predict'],2048,2048,'native_generation_budget')
    integer(ready['generation_limit'],2048,2048,'native_generation_budget')
    require(count+maximum<=ctx,'native_context_budget')
    require(r['stop'] is True and r['stop_type']=='eos' and r['truncated'] is False
            and r['stopping_word']=='','native_generation_incomplete')
    timings=r['timings'];require(isinstance(timings,dict),'native_timing_shape')
    cached=integer(timings['cache_n'],0,ctx,'native_cache_count')
    require(cached==0,'native_actual_cache_reuse')
    processed=integer(timings['prompt_n'],1,6144,'native_processed_count')
    evaluated=integer(r['tokens_evaluated'],1,6144,'native_evaluated_count')
    require(processed==count and evaluated==count and processed+cached==evaluated,'native_prompt_accounting')
    generated=integer(r['tokens_predicted'],1,maximum,'native_generated_count')
    require(integer(timings['predicted_n'],1,maximum,'native_generated_count')==generated,'native_generation_accounting')
    ids=token_ids(r['tokens'],maximum,'native_generated_tokens')
    # b12110 process_token pushes every sampled token, including terminal EOS.
    require(len(ids)==generated,'native_generation_accounting')
    history=integer(r['tokens_cached'],1,ctx,'native_slot_history_count')
    # Single slot, no speculation/shift/reuse: terminal EOS is returned but never
    # added to the next decode batch. It is therefore absent from slot history.
    require(history==count+generated-1,'native_slot_history_accounting')
    require(count+generated<=ctx,'native_context_budget')
    for name in ('prompt_ms','predicted_ms'):
        require(type(timings[name]) in (int,float) and math.isfinite(timings[name]) and timings[name]>=0,'native_timing_value')
    params=r['generation_settings']
    require(isinstance(params,dict) and 'n_ctx' not in params and 'params' not in params,'native_generation_settings_shape')
    for name in ('seed','n_predict','max_tokens','repeat_last_n','mirostat','n_keep','n_probs','min_keep'):
        expected={'seed':42,'n_predict':2048,'max_tokens':2048}.get(name,0)
        integer(params[name],expected,expected,'native_sampling_count')
    require(params['samplers']==request['samplers']==['temperature'],'native_sampling_method')
    for name in ('ignore_eos','stream'):
        require(params[name] is False and request[name] is False,'native_sampling_flag')
    require(params['stop']==request['stop']==[] and params['lora']==[]
            and params['speculative.types']=='none' and params['backend_sampling'] is False,'native_sampling_method')
    integer(request['top_k'],40,40,'native_request_count')
    integer(params['top_k'],40,40,'native_sampling_count')
    numeric={'temperature':.2,'dynatemp_range':0.,'dynatemp_exponent':1.,
        'top_p':.95,'min_p':.05,'typical_p':1.,'repeat_penalty':1.,'presence_penalty':0.,
        'frequency_penalty':0.,'dry_multiplier':0.,'xtc_probability':0.}
    for name,expected in numeric.items():
        same_number(request[name],expected,'native_requested_sampling')
        same_number(params[name],expected,'native_resolved_sampling')
    for name,expected in [('seed',42),('n_cmpl',1),('n_cache_reuse',0),('n_keep',0),('n_probs',0),
                          ('repeat_last_n',0),('mirostat',0),('t_max_predict_ms',0)]:
        integer(request[name],expected,expected,'native_request_count')
    require(request['cache_prompt'] is False and request['return_tokens'] is True,'native_request_cache_or_tokens')
    expected_request={k:v for k,v in request.items() if k not in ('prompt','json_schema')}
    require(canonical(ready['requested_sampling'])==canonical(expected_request),'native_request_ready_binding')
    require(isinstance(params['grammar'],str) and params['grammar'] and params['grammar_lazy'] is False
            and params['grammar_triggers']==[],'native_constrained_decoding')
    payload=r['content']
    require(isinstance(payload,str) and payload.isascii() and len(payload.encode())<=MAX_ARTIFACT_BYTES,
            'model_payload_bound_or_ascii')
    return payload.encode('ascii'),{'contract':CONTRACT,'context':ctx,'slot_id':sid,
        'prompt_tokens':count,'processed_prompt_tokens':processed,'actual_cache_reuse':cached,
        'generated_tokens':generated,'generated_token_ids':len(ids),'slot_history_tokens':history,
        'stop_reason':r['stop_type'],'truncated':False}
