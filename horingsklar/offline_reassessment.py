"""Task002 read-only saved-response reassessment. No runtime imports or inference."""
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
import re

from .admission import admit,require
from .common import (Failure,MAX_ARTIFACT_BYTES,StopControl,canonical,code_fingerprint,
                     read_json,reference_clock,sha)
from .model_dev import REAL_METHOD,adapt
from .native_response import CONTRACT,SOURCE_COMMIT,integer,validate_native_response
from . import v2
from .v2_io import write_artifact

ORIGINAL_COMMIT='4c578e228856780deb085927a8325b1ac36e9180'
IMPLEMENTATION_COMMIT='ab113fec974883569469d547c57db1c7e75bfa7e'
ORIGINAL_RESPONSE_SHA='66401209b8e49771c1d16ccd1369b0922570d4854e1f08e545b7140e3fe631a8'
ORIGINAL_MANIFEST_SHA='b6fc4788f40e63fb0e383f56bcb065547de243302fe8271ae0b9ec37a39934f0'
ORIGINAL_FROZEN_SHA='a1b1c774fa4e923658cf0fccdfa0fb5f9e9425044240b67a46b426ace2626870'
ORIGINAL_VERDICT='unexpected_prompt_cache_reuse'
ORIGINAL_DIRECTORY=Path('evidence/task001/real-attempt/task001-completion-20261111T161807120933Z/real')


def bounded(path):
    require(path.is_file() and not path.is_symlink(),'offline_regular_file_required')
    with path.open('rb') as stream:raw=stream.read(MAX_ARTIFACT_BYTES+1)
    require(len(raw)<=MAX_ARTIFACT_BYTES,'offline_artifact_byte_limit')
    return raw


def load_saved(directory,stop=None):
    """Anchor to the ORIGINAL commit/manifest, not an editable replacement manifest.

    The fixed manifest digest was verified against the Task001 committed snapshot.
    Copies can be moved/exported: no runtime paths or assets are dereferenced.
    """
    stop=stop or StopControl();stop.check()
    manifest_raw=bounded(directory/'manifest.json')
    require(sha(manifest_raw)==ORIGINAL_MANIFEST_SHA,'offline_original_manifest_changed')
    manifest=read_json(directory/'manifest.json',MAX_ARTIFACT_BYTES)
    require(isinstance(manifest,dict) and all(isinstance(k,str) and k not in ('.','..')
        and not any(c in k for c in '/\\:') and isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v)
        for k,v in manifest.items()),'offline_manifest_shape')
    require({p.name for p in directory.iterdir()}==set(manifest)|{'manifest.json'},'offline_artifact_set')
    raw={}
    for name,digest in manifest.items():
        stop.check();raw[name]=bounded(directory/name)
        require(sha(raw[name])==digest,'offline_artifact_digest')
    require(sha(raw['raw-response.bin'])==ORIGINAL_RESPONSE_SHA,'offline_original_response_changed')
    require(sha(raw['frozen-manifest.json'])==ORIGINAL_FROZEN_SHA,'offline_original_freeze_changed')
    data={name:read_json(directory/name,MAX_ARTIFACT_BYTES) for name in manifest
          if name.endswith('.json') or name=='raw-response.bin'}
    frozen=data['frozen-manifest.json'];record=data['attempt.json']
    require(isinstance(frozen,dict) and all(name in manifest and manifest[name]==digest
            for name,digest in frozen.items()),'offline_frozen_binding')
    needed={'completion-request.json','prompt-tokens.json','slots.json','properties.json',
        'tokenization.json','formatted-prompt.json','detokenized.json','runtime-ready.json',
        'output-schema.json','assets.json','launch.json','freeze-context.json','packet.json','ledger.json','settings.json','messages.json'}
    require(needed<=set(frozen),'offline_missing_frozen_context')
    integer(record['schema_version'],2,2,'offline_attempt_version')
    require(record['kind']=='LOCAL_MODEL_DEVELOPMENT' and record['state']=='rejected'
        and record['verdict']==ORIGINAL_VERDICT and record['send_intent'] is True
        and record['budget_consumed_or_locked'] is True,'offline_original_verdict_changed')
    for name in ('requests_reserved','requests_sent','requests_completed'):
        integer(record[name],1,1,'offline_attempt_accounting')
    require(record['response_sha256']==ORIGINAL_RESPONSE_SHA and
            record['frozen_manifest_sha256']==ORIGINAL_FROZEN_SHA,'offline_attempt_binding')
    outcome=data['outcome.json']
    require(outcome['failure_code']==ORIGINAL_VERDICT and outcome['status']=='unsuccessful_attempt',
            'offline_original_verdict_changed')
    context=data['freeze-context.json']
    require(context['engine_sha256']==outcome['engine_sha256'] and context['method']==REAL_METHOD,
            'offline_historical_engine_binding')
    clock=reference_clock(record['binding']['reference_clock'])
    packet=admit(data['packet.json'],clock);book=v2.ledger(packet,clock)
    require(canonical(book)==raw['ledger.json'],'offline_ledger_binding')
    require(book['binding']==record['binding']==context['binding'],'offline_packet_binding')
    require(context['fixture_sha256']==sha(raw['packet.json']) and
            context['settings_sha256']==sha(raw['settings.json']),'offline_freeze_context_binding')
    require(data['raw-response.transport.json']['response_complete'] is True
            and data['raw-response.transport.json']['prefix_only'] is False
            and data['raw-response.transport.json']['status']==200,'offline_transport_incomplete')
    return data,{'original_commit':ORIGINAL_COMMIT,'implementation_commit':IMPLEMENTATION_COMMIT,
        'original_response_sha256':ORIGINAL_RESPONSE_SHA,'original_manifest_sha256':ORIGINAL_MANIFEST_SHA,
        'frozen_manifest_sha256':ORIGINAL_FROZEN_SHA,'attempt_sha256':sha(raw['attempt.json']),
        'historical_engine_sha256':context['engine_sha256'],'binding':book['binding'],
        'verified_artifacts':len(manifest),'verified_frozen_artifacts':len(frozen)}


def temporal_inventory(payload,book):
    """Describe actual selections without changing them or inventing replacements."""
    import json
    from .common import no_duplicates
    value=json.loads(payload.decode('ascii'),object_pairs_hook=no_duplicates)
    rows=value.get('temporal') if isinstance(value,dict) else None
    if not isinstance(rows,list):return {'available':False}
    ids=[r.get('id') for r in rows if isinstance(r,dict) and isinstance(r.get('id'),str)]
    counts=Counter(ids);allowed={c['id'] for c in book['candidates'] if c['kind']=='date'}
    return {'available':True,'rows':rows,'duplicates':[{'id':i,'count':count,
        'roles':[r.get('role') for r in rows if isinstance(r,dict) and r.get('id')==i]}
        for i,count in sorted(counts.items()) if count>1],
        'missing_ids':sorted(allowed-set(ids)),'unknown_ids':sorted(set(ids)-allowed)}


def reassess(directory,out,stop=None):
    """New versioned report; never write into or replace Task001 artifacts."""
    stop=stop or StopControl();stop.check()
    require(not out.resolve().is_relative_to(directory.resolve()),'offline_output_overlaps_original')
    data,provenance=load_saved(directory,stop)
    report={'schema_version':1,'type':'OFFLINE_RUNTIME_REASSESSMENT','contract':CONTRACT,
        'runtime_source_commit':SOURCE_COMMIT,'original':{**provenance,'execution_verdict':ORIGINAL_VERDICT},
        'corrector_engine_sha256':code_fingerprint(),'recorded_at':datetime.now(timezone.utc).isoformat(),
        'runtime_contract':{'status':'not_evaluated'},'proposal':{'status':'not_evaluated'},
        'original_attempt_modified':False,'historical_completion_requests':1,'new_model_calls':0,
        'new_requests_reserved':0,'new_requests_sent':0,'budget_remaining':0,
        'accepted_prediction_created':False,'semantic_correctness_proven':False}
    payload=None
    try:
        stop.check()
        payload,accounting=validate_native_response(data['raw-response.bin'],data)
        report['runtime_contract']={'status':'accepted','accounting':accounting}
    except Failure as exc:
        report['runtime_contract']={'status':'rejected','code':str(exc)}
    if payload is not None:
        report['proposal']['payload_sha256']=sha(payload)
        try:
            stop.check();adapt(payload,data['ledger.json'],REAL_METHOD)
            report['proposal'].update(status='structurally_valid_no_prediction_created',code=None)
        except Failure as exc:
            report['proposal'].update(status='rejected',code=str(exc))
        report['proposal']['temporal_inventory']=temporal_inventory(payload,data['ledger.json'])
    stop.check();out.mkdir(parents=True,exist_ok=False)
    write_artifact(out/'reassessment.json',report)
    if payload is not None:write_artifact(out/'unchanged-content.bin',payload,raw=True)
    lines=['# OFFLINE reassessment — Task 002','',
        f'Original commit: `{ORIGINAL_COMMIT}`.',f'Original response SHA-256: `{ORIGINAL_RESPONSE_SHA}`.',
        f'Original execution verdict (unchanged): `{ORIGINAL_VERDICT}`.',
        f"New runtime contract: `{CONTRACT}`; verdict: **{report['runtime_contract']['status']}**.",
        f"Unchanged proposal: **{report['proposal']['status']}**; code: `{report['proposal'].get('code')}`.",
        '', 'Zero new model calls, reservations or requests. Original budget remains consumed.',
        'No deduplication, completion of missing IDs, role repair, answer substitution or accepted card.',
        'This is offline contract validation of one synthetic development response, not accuracy,',
        'human evaluation, held-out evidence or a speed comparison. Mechanical checks do not prove semantics.',
        '', 'See reassessment.json for manifest/frozen/attempt bindings and computed temporal inventory.']
    write_artifact(out/'report.md',('\n'.join(lines)+'\n').encode(),raw=True)
    write_artifact(out/'manifest.json',{p.name:sha(p.read_bytes()) for p in sorted(out.iterdir())})
    return report
