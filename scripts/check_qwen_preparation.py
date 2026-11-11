"""Task001 mock/preflight acceptance. Never launches or downloads a runtime."""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests'))
from test_model_dev import Fake,artificial_payload
from horingsklar.common import canonical,read_json,write_json
from horingsklar.model_dev import load_input,output_schema,prompt,accepted_envelope,save_mock
from horingsklar.model_attempt import AttemptJournal,mock_attempt


def main():
    out=ROOT/'runs'/('qwen-preparation-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir(parents=True)
    commands=[]
    def command(name,args,expected=0):
        argv=[sys.executable,'-X','utf8',*map(str,args)]
        p=subprocess.run(argv,cwd=ROOT,env={**os.environ,'PYTHONUTF8':'1'},capture_output=True,encoding='utf-8',timeout=60)
        (out/(name+'.stdout.txt')).write_bytes(p.stdout.encode('utf-8'))
        (out/(name+'.stderr.txt')).write_bytes(p.stderr.encode('utf-8'))
        commands.append({'argv':argv,'cwd':str(ROOT),'exit':p.returncode,'expected':expected})
        write_json(out/'commands.json',commands)
        assert p.returncode==expected,(name,p.returncode)
    command('mock-unit',['-m','unittest','discover','-s','tests','-p','test_model_dev.py','-v'])
    command('setup',['-m','horingsklar','qwen-prepare','--out',out/'setup'],2)
    setup=read_json(out/'setup/setup.json')
    assert setup['model_calls']==0 and not setup['new_completion_request_reserved']
    packet,book,clock=load_input();schema=output_schema(book)
    fake=Fake(canonical(artificial_payload(book)))
    response,record=mock_attempt(fake,AttemptJournal(out/'mock-attempt.json'),book['binding'],prompt(packet,book,schema),schema)
    envelope=accepted_envelope(packet,book,response['raw'],record)
    save_mock(out/'accepted-mock',packet,book,envelope)
    command('mock-replay',['-m','horingsklar','qwen-mock-replay',out/'accepted-mock'])
    shutil.copytree(out/'accepted-mock',out/'tampered-mock')
    (out/'tampered-mock/card.md').write_text('ARTIFICIAL TAMPER CHECK\n',encoding='utf-8')
    command('tamper',['-m','horingsklar','qwen-mock-replay',out/'tampered-mock'],1)
    write_json(out/'summary.json',{'evidence_class':'ARTIFICIAL_MOCK_AND_SYNTHETIC_SETUP',
        'real_completion_requests_reserved':0,'real_completion_requests_sent':0,
        'real_completion_requests_completed':0,'mock_requests':fake.calls,
        'setup_verdict':setup['failure_code'],'replay_new_model_calls':0,
        'accepted_real_model_proposal':False})
    print(json.dumps({'evidence':str(out),'model_calls':0,'setup_verdict':setup['failure_code']}))


if __name__=='__main__':main()
