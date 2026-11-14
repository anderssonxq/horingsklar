"""Run the actual reusable product path once per labelled synthetic notice.

Requires explicit --live; every facts/summary completion appends to the current
issue#2 development journal. The historical capped allowance stays unchanged.
No automatic retry, response repair or deterministic substitution.
"""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from horingsklar.common import read_json,write_json
from horingsklar.product import ProductService
from horingsklar.local_storage import configure


def main():
    configure(ROOT)
    parser=argparse.ArgumentParser();parser.add_argument('--live',action='store_true',required=True)
    parser.add_argument('--example',action='append');args=parser.parse_args()
    examples=read_json(ROOT/'examples/notices.json')
    if args.example:
        unknown=set(args.example)-{x['id'] for x in examples}
        if unknown:parser.error('Unknown example: '+', '.join(sorted(unknown)))
        examples=[x for x in examples if x['id'] in args.example]
    folder=ROOT/'runs'/('product-examples-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    folder.mkdir(parents=True)
    service=ProductService(development=True);outcomes=[]
    try:
        for example in examples:
            answer=service.analyse({**example,'kind':'SYNTHETIC','synthetic_confirm':True,'mode':'model'},progress=lambda text:print(text,flush=True))
            result=answer['result'];checks={}
            if result:
                checks={'real_model':result['model_calls'] in (1,2) and result['model_calls']==answer['metadata']['model_calls'],'source_linked':bool(result['deadline']['evidence']),
                    'review_draft':result['draft_only'] is True}
                if example['id']=='library':checks.update(deadline=result['deadline']['date']['value']=='2026-12-01',
                    meeting=any(e['date']['value']=='2026-11-20' for e in result['events']),audience=result['audience']['state']=='known')
                elif example['id']=='transport':checks.update(deadline=result['deadline']['date']['value']=='2026-12-15',
                    category=result['subject']['value']=='transport',case_reference=result['case_reference']['value']=='2026/456',
                    event_audience=bool(result['event_audience']) and all('reisende' in e['wording'] for e in result['event_audience']))
                elif example['id']=='uncertain':checks.update(no_invented_year=result['deadline']['date']['value'] is None,
                    no_invented_time=result['deadline']['time']['value'] is None,no_invented_audience=result['audience']['value'] is None)
                elif example['id']=='compact-road':checks.update(deadline=result['deadline']['date']['value']=='2026-12-09',
                    deadline_time=result['deadline']['time']['value']=='14:30',case_reference=result['case_reference']['value']=='2026/6421',
                    meeting=any(e['role']=='meeting' and e['date']['value']=='2026-11-23' and e['time']['value']=='18:15' for e in result['events']),
                    separate_audiences=bool(result['audience']['value']) and bool(result['event_audience']))
                elif example['id']=='compact-uncertain':checks.update(no_invented_year=result['deadline']['date']['value'] is None,
                    missing_year='missing_year' in result['deadline']['date']['reasons'],no_invented_time=result['deadline']['time']['value'] is None,
                    no_invented_audience=result['audience']['value'] is None,case_reference=result['case_reference']['value']=='2027/258',
                    webinar=any(e['role']=='webinar' and e['date']['value']=='2027-01-28' and e['time']['value']=='16:45' for e in result['events']))
                elif example['id']=='overview-library':checks.update(summary=bool(result.get('overview',{}).get('summary')),
                    deadline=result['deadline']['date']['value']=='2026-12-18',audience=result['audience']['value'] is not None,
                    attendees=bool(result['event_audience']),case_reference=result['case_reference']['value']=='2026/963')
                else:checks.update(unsupported_subject=result['subject']['value'] is None)
            outcomes.append({'example':example['id'],'run':answer['directory'],'metadata':answer['metadata'],
                'checks':checks,'useful_card':answer['metadata']['status']=='saved' and bool(checks) and all(checks.values())})
            write_json(folder/'outcomes.json',outcomes)
            print(json.dumps({'example':example['id'],'status':answer['metadata']['status'],
                'elapsed_seconds':answer['metadata']['elapsed_seconds'],'checks':checks}),flush=True)
            if answer['metadata']['failure_code'] in ('model_assets_missing','runtime_assets_missing','prototype_development_allowance_exhausted'):break
    finally:service.close()
    print('Saved product runs:',folder)
    return 0 if len(outcomes)==len(examples) and all(x['useful_card'] for x in outcomes) else 2


if __name__=='__main__':raise SystemExit(main())
