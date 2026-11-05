"""Focused v2 CLI acceptance: synthetic only, no model calls."""
import json
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from horingsklar.common import read_json,write_json


def main():
    out=ROOT/'runs'/('v2-acceptance-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir(parents=True)
    records=[]; runs={}
    def cli(name,args,expected=0):
        argv=[sys.executable,'-X','utf8','-m','horingsklar',*map(str,args)]
        p=subprocess.run(argv,cwd=ROOT,env={**os.environ,'PYTHONUTF8':'1'},capture_output=True,encoding='utf-8',timeout=30)
        (out/(name+'.stdout.txt')).write_bytes(p.stdout.encode('utf-8'));(out/(name+'.stderr.txt')).write_bytes(p.stderr.encode('utf-8'))
        records.append({'argv':argv,'cwd':str(ROOT),'exit':p.returncode,'expected':expected});write_json(out/'commands.json',records)
        if p.returncode!=expected:raise RuntimeError('Unexpected v2 CLI outcome: '+name)
        return json.loads(p.stdout)
    for name in ('normal','missing_year','invalid_date','invalid_time','no_time','conflict_time','conflict_date','dst_gap','dst_fold','postponed','withdrawn','alternative'):
        record=cli(name,['run-v2','fixtures/v2/'+name+'.json','--clock','2026-11-05T12:00:00+01:00','--out',out/name])
        runs[name]=record['directory'];cli(name+'-verify',['verify',record['directory']])
    assert read_json(Path(runs['normal'])/'result.json')['status']=='ready_for_review'
    record=cli('supplied',['run-v2','fixtures/v2/alternative.json','--clock','2026-11-05T12:00:00+01:00','--proposal','fixtures/v2/alternative.proposal.json','--out',out/'supplied'])
    cli('supplied-verify',['verify',record['directory']])
    base=read_json(Path(runs['alternative'])/'result.json');other=read_json(Path(record['directory'])/'result.json')
    assert base['deadline']['date']['state']=='unspecified' and other['deadline']['time']['value']=='14:00'
    assert other['audience']['value']=='Vi ber kommuner i Innlandet om skriftlige merknader.'
    assert other['model_calls']==0
    write_json(out/'summary.json',{'synthetic_development_only':True,'model_calls':0,'runs':runs,'supplied_run':record['directory']})
    print('Evidence:',out)


if __name__=='__main__':main()
