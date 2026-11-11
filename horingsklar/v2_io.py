"""v2 persistence, replay and structural contracts. No inference."""
import platform
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .admission import admit, require
from .common import Failure, StopControl, canonical, code_fingerprint, read_json, reference_clock, sha, write_json, MAX_ARTIFACT_BYTES
from .catalogue import catalogue_hash
from . import v2


def write_artifact(path, value, raw=False):
    """Enforce the replay reader's encoded-byte bound before persistence."""
    data = value if raw else canonical(value)
    require(isinstance(data, bytes) and len(data) <= MAX_ARTIFACT_BYTES,
            'artifact_byte_limit_exceeded')
    path.write_bytes(data)


def validate_binding(b):
    from .contracts import keys, string, need
    keys(b,'packet_id packet_sha256 source_sha256 reference_clock catalogue_version catalogue_sha256')
    string(b['packet_id'],64)
    need(isinstance(b['source_sha256'],dict) and len(b['source_sha256'])==1)
    import re
    for x in [b['packet_sha256'],b['catalogue_sha256'],*b['source_sha256'].values()]:
        need(isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None)
    need(b['catalogue_sha256']==catalogue_hash())
    from .catalogue import CATALOGUE
    need(b['catalogue_version']==CATALOGUE['version'])
    reference_clock(b['reference_clock'])


def validate_result(r):
    from .contracts import keys, need, string, evidence_ids, strings, temporal, CALENDAR
    keys(r,'schema_version method binding packet_id input_kind reference_clock status draft_only model_calls semantic_correctness_proven deadline events publication_dates audience case_reference subject event_audience unassigned_dates temporal_dispositions')
    need(type(r['schema_version']) is int and r['schema_version']==2 and r['method'] in v2.METHODS)
    validate_binding(r['binding'])
    need(r['packet_id']==r['binding']['packet_id'] and r['reference_clock']==r['binding']['reference_clock'])
    need(r['input_kind'] in ('SYNTHETIC','REAL_EXCERPT') and r['status'] in ('ready_for_review','needs_review','abstain'))
    need(r['draft_only'] is True and r['semantic_correctness_proven'] is False and type(r['model_calls']) is int and r['model_calls']==0)
    def comp(c,kind):
        keys(c,'state value reasons')
        need(c['state'] in ('known','unspecified','unclear'))
        strings(c['reasons'])
        need((c['value'] is not None)==(c['state']=='known'))
        temporal(c['value'],kind)
    def group(g,event=False):
        keys(g,'date time calendar evidence'+(' role' if event else ''))
        comp(g['date'],'date'); comp(g['time'],'time'); evidence_ids(g['evidence'])
        keys(g['calendar'],'status days instant')
        need(g['calendar']['status'] in (*CALENDAR,'unknown_date','unknown_time'))
        need(g['calendar']['days'] is None or type(g['calendar']['days']) is int)
        temporal(g['calendar']['instant'],'timestamp')
        if g['date']['state']!='known':
            need(g['calendar']['days'] is None)
        if g['date']['state']!='known' or g['time']['state']!='known':
            need(g['calendar']['instant'] is None)
    group(r['deadline'])
    for field,roles in [('events',('meeting','site_visit','webinar')),('publication_dates',('publication',))]:
        need(isinstance(r[field],list) and len(r[field])<=128)
        for e in r[field]:
            group(e,True); need(e['role'] in roles)
    for field in ('audience','case_reference','subject'):
        c=r[field]
        keys(c,'state value evidence'+(' label' if field=='subject' else ''))
        need(c['state'] in ('known','unspecified','unclear'))
        need((c['value'] is not None)==(c['state']=='known'))
        if c['value'] is not None:
            string(c['value'])
        evidence_ids(c['evidence'])
        if field=='subject':
            from .catalogue import CATALOGUE
            need(c['label'] is None if c['value'] is None else c['value'] in CATALOGUE['categories'] and c['label']==CATALOGUE['categories'][c['value']]['label'])
    need(isinstance(r['event_audience'],list) and len(r['event_audience'])<=128)
    for e in r['event_audience']:
        keys(e,'evidence wording'); evidence_ids([e['evidence']]); string(e['wording'])
    evidence_ids(r['unassigned_dates'])
    need(isinstance(r['temporal_dispositions'],list) and len(r['temporal_dispositions'])<=128)
    ids=[]
    for row in r['temporal_dispositions']:
        keys(row,'id role reason'); evidence_ids([row['id']]); need(row['role'] in v2.ROLES)
        need(row['reason']=='qualified_or_invalid' if row['role']=='excluded' else row['reason'] is None)
        ids.append(row['id'])
    need(len(set(ids))==len(ids))
    need(r['unassigned_dates']==[x['id'] for x in r['temporal_dispositions'] if x['role']=='unresolved'])


def validate_metadata(m):
    from .contracts import validate_metadata as validate_v1
    require(isinstance(m,dict) and type(m.get('schema_version')) is int and m['schema_version']==2,'unsupported_saved_metadata_version')
    require(m.get('method') in v2.METHODS,'v2_metadata_method')
    validate_binding(m.get('binding'))
    old=dict(m)
    old.pop('binding'); old.pop('method'); old['schema_version']=1
    validate_v1(old)


def validate_saved_interpretation(packet,meta,result,book,proposal):
    """Check persisted evidence/proposal without regenerating extraction or facts."""
    from .contracts import keys,need,string,evidence_ids,temporal,strings
    keys(book,'schema_version input_kind binding candidates offset_unit interval')
    need(type(book['schema_version']) is int and book['schema_version']==2)
    clock=reference_clock(meta['reference_clock'])
    need(book['binding']==v2.binding(packet,clock)==meta['binding']==result['binding'])
    need(book['input_kind']==packet['input_kind']==result['input_kind'])
    need(book['offset_unit']=='unicode_code_point' and book['interval']=='half_open')
    need(isinstance(book['candidates'],list) and len(book['candidates'])<=128)
    source=packet['sources'][0];text=source['text'];seen=[]
    for c in book['candidates']:
        keys(c,'source_id source_sha256 kind start end id quote context_start context_end context value hint problem')
        need(c['source_id']==source['source_id'] and c['source_sha256']==source['text_sha256'])
        need(c['kind'] in ('date','reference','subject','passage'))
        need(all(type(c[k]) is int for k in ('start','end','context_start','context_end')))
        need(0<=c['context_start']<=c['start']<c['end']<=c['context_end']<=len(text))
        need(c['quote']==text[c['start']:c['end']] and c['context']==text[c['context_start']:c['context_end']])
        ident={k:c[k] for k in ('source_id','source_sha256','kind','start','end')}
        need(c['id']=='ev-'+sha(canonical(ident))[:24]);seen.append(c['id'])
        need(c['hint'] is None or isinstance(c['hint'],str))
        need(c['problem'] is None or isinstance(c['problem'],str))
        if c['kind']=='date':
            keys(c['value'],'date time date_wording');string(c['value']['date_wording'])
            for part in ('date','time'):
                value=c['value'][part];keys(value,'state value reasons')
                need(value['state'] in ('known','unclear','unspecified'))
                need((value['value'] is not None)==(value['state']=='known'))
                temporal(value['value'],part);strings(value['reasons'])
        elif c['kind']=='subject':
            from .catalogue import CATALOGUE
            need(isinstance(c['value'],list) and 0<len(c['value'])<=10)
            need(all(isinstance(v,str) and v in CATALOGUE['categories'] for v in c['value']))
        else:
            string(c['value'])
            need(c['value']==c['quote'] if c['kind']=='passage' else c['value'] in c['quote'])
    need(len(set(seen))==len(seen))
    v2.validate_proposal(book,proposal)
    need(proposal['method']==meta['method']==result['method'])
    need(result['temporal_dispositions']==proposal['temporal'])
    for field in ('audience','case_reference'):
        need(result[field]['evidence']==proposal[field])
    need([e['evidence'] for e in result['event_audience']]==proposal['event_audience'])
    for field,roles in [('events',('meeting','site_visit','webinar')),('publication_dates',('publication',))]:
        need([(g['role'],g['evidence']) for g in result[field]]==[(r['role'],[r['id']]) for r in proposal['temporal'] if r['role'] in roles])
    need(result['deadline']['evidence']==[r['id'] for r in proposal['temporal'] if r['role']=='deadline'])
    topic=proposal['subject']
    need(result['subject']['evidence']==([topic['id']] if topic else []))
    need(result['subject']['value']==(topic['category'] if topic else None))


def run(packet_path,output_root,clock_text,proposal_path=None,stop=None):
    stop=stop or StopControl()
    started=time.monotonic(); stamp=datetime.now(timezone.utc)
    name=stamp.strftime('%Y%m%dT%H%M%S%fZ')+'-'+uuid.uuid4().hex[:8]
    out=output_root/name; out.mkdir(parents=True,exist_ok=False)
    meta={'schema_version':2,'run_id':name,'version':'0.2.0','python':platform.python_version(),
          'engine_sha256':code_fingerprint(),'catalogue_sha256':catalogue_hash(),'started_at':stamp.isoformat(),
          'reference_clock':None,'stages_completed':[],'model_calls':0,'status':'rejected','failure_code':None,
          'method':v2.METHODS[1] if proposal_path else v2.METHODS[0],'binding':None}
    try:
        stop.check(); clock=reference_clock(clock_text)
        packet=admit(read_json(packet_path),clock)
        meta['binding']=v2.binding(packet,clock); meta['reference_clock']=clock.isoformat()
        write_artifact(out/'packet.json',packet); meta['stages_completed'].append('admission')
        stop.check(); book=v2.ledger(packet,clock)
        write_artifact(out/'ledger.json',book); meta['stages_completed'].append('ledger')
        stop.check(); proposal=read_json(proposal_path,MAX_ARTIFACT_BYTES) if proposal_path else v2.baseline(book)
        v2.validate_proposal(book,proposal)
        require(proposal['method']==meta['method'],'v2_method_mismatch')
        write_artifact(out/'decision.json',proposal); meta['stages_completed'].append('interpretation')
        stop.check(); result=v2.resolve(book,proposal,clock); validate_result(result)
        write_artifact(out/'result.json',result); meta['stages_completed'].append('resolution')
        stop.check(); write_artifact(out/'card.md',v2.render(packet,book,result).encode('utf-8'),raw=True)
        meta['stages_completed'].append('rendering'); stop.check(); meta['status']=result['status']
    except Failure as exc:
        meta['failure_code']=str(exc)
    except (OSError,ValueError,TypeError,KeyError,RecursionError):
        meta['failure_code']='processing_error'
    meta.update(elapsed_seconds=round(time.monotonic()-started,6),finished_at=datetime.now(timezone.utc).isoformat(),stop_checks=stop.checks)
    if meta['failure_code']:
        write_artifact(out/'failure.json',{'status':'rejected','code':meta['failure_code']})
    write_artifact(out/'metadata.json',meta)
    write_artifact(out/'manifest.json',{p.name:sha(p.read_bytes()) for p in sorted(out.iterdir())})
    return out,meta['status'],meta['failure_code']


def verify(directory,meta,stop):
    validate_metadata(meta)
    require(meta['engine_sha256']==code_fingerprint(),'engine_version_changed')
    clock=reference_clock(meta['reference_clock']); packet=admit(read_json(directory/'packet.json'),clock)
    stop.check(); book=v2.ledger(packet,clock)
    require(canonical(book)==(directory/'ledger.json').read_bytes(),'v2_ledger_changed')
    require(book['binding']==meta['binding'],'v2_metadata_binding')
    stop.check(); proposal=read_json(directory/'decision.json',MAX_ARTIFACT_BYTES)
    v2.validate_proposal(book,proposal)
    require(proposal['method']==meta['method'],'v2_method_mismatch')
    if meta['method']==v2.METHODS[0]:
        require(proposal==v2.baseline(book),'v2_baseline_changed')
    stop.check(); result=v2.resolve(book,proposal,clock)
    require(meta['status']==result['status'],'status_mismatch')
    require(canonical(result)==(directory/'result.json').read_bytes(),'v2_result_changed')
    stop.check(); require((directory/'card.md').read_bytes()==v2.render(packet,book,result).encode('utf-8'),'v2_card_changed')
    stop.check()
    return {'verified':True,'schema_version':2,'model_calls':0,'semantic_correctness_proven':False}
