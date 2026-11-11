"""Focused mock/process tests; optional non-generating pinned runtime preflight.

There is deliberately no --generate option in this acceptance script.
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from horingsklar.common import write_json


def main():
    p=argparse.ArgumentParser();p.add_argument('--preflight',action='store_true');args=p.parse_args()
    out=ROOT/'runs'/('live-checks-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir(parents=True);commands=[]
    jobs=[('orchestration',['-m','unittest','discover','-s','tests','-p','test_qwen_live.py','-v']),
          ('owned-process',['-m','unittest','discover','-s','tests','-p','test_owned_process.py','-v'])]
    if args.preflight:jobs.append(('preflight',['-m','horingsklar','qwen-live','--out',str(out/'runtime-preflight')]))
    for name,job in jobs:
        argv=[sys.executable,'-X','utf8',*job]
        process=subprocess.run(argv,cwd=ROOT,capture_output=True,encoding='utf-8',
                               env={**os.environ,'PYTHONUTF8':'1'},timeout=150)
        for kind,value in [('stdout',process.stdout),('stderr',process.stderr)]:
            (out/(name+'.'+kind+'.txt')).write_bytes(value.encode())
        commands.append({'argv':argv,'cwd':str(ROOT),'exit':process.returncode})
        write_json(out/'commands.json',commands)
        if process.returncode:raise RuntimeError('Live preparation check failed; inspect bounded logs')
    write_json(out/'summary.json',{'real_completion_requests':0,'mock_and_harmless_process_tests':True,
        'non_generating_real_preflight':args.preflight})
    print(json.dumps({'evidence':str(out),'completion_requests':0}))


if __name__=='__main__':main()
