"""Offline audit acceptance. No runtime launch, model assets or inference."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from horingsklar.common import read_json,write_json
from horingsklar.offline_reassessment import ORIGINAL_DIRECTORY


def main():
    out=ROOT/'runs'/('task002-checks-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir(parents=True);commands=[]
    def call(name,args,expected=0):
        argv=[sys.executable,'-X','utf8',*map(str,args)]
        p=subprocess.run(argv,cwd=ROOT,capture_output=True,encoding='utf-8',timeout=60,
                         env={**os.environ,'PYTHONUTF8':'1'})
        for kind,content in [('stdout',p.stdout),('stderr',p.stderr)]:
            (out/(name+'.'+kind+'.txt')).write_bytes(content.encode())
        commands.append({'argv':argv,'cwd':str(ROOT),'exit':p.returncode,'expected':expected})
        write_json(out/'commands.json',commands)
        if p.returncode!=expected:raise RuntimeError('Offline check failed; inspect retained logs')
    call('unit',['-m','unittest','discover','-s','tests','-p','test_native_response.py','-v'])
    source=ROOT/ORIGINAL_DIRECTORY
    before={p.name:p.read_bytes() for p in source.iterdir()}
    call('audit',['-m','horingsklar','qwen-response-audit',source,'--out',out/'reassessment'])
    report=read_json(out/'reassessment/reassessment.json')
    assert report['runtime_contract']['status']=='accepted'
    assert report['proposal']['code']=='v2_temporal_coverage'
    assert report['new_model_calls']==0 and report['budget_remaining']==0
    copied=out/'tampered';shutil.copytree(source,copied)
    (copied/'slots.json').write_bytes((copied/'slots.json').read_bytes()+b' ')
    call('tamper',['-m','horingsklar','qwen-response-audit',copied,'--out',out/'must-not-exist'],1)
    assert not (out/'must-not-exist').exists()
    assert before=={p.name:p.read_bytes() for p in source.iterdir()}
    write_json(out/'summary.json',{'original_bytes_preserved':True,'new_model_calls':0,
        'runtime_launched':False,'model_or_tokenizer_loaded':False,'original_budget_consumed':True,
        'runtime_contract_verdict':report['runtime_contract']['status'],
        'offline_proposal_verdict':report['proposal']['code']})
    print(json.dumps({'evidence':str(out),'new_model_calls':0,'runtime':'accepted','proposal':'v2_temporal_coverage'}))


if __name__=='__main__':main()
