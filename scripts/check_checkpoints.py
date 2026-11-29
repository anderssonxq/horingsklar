"""Executed commands and evidence for the two local development checkpoints."""
import argparse
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from horingsklar.common import read_json, write_json


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('checkpoint', choices=['A', 'B'])
    args = parser.parse_args()
    out = ROOT / 'runs' / ('checkpoint-' + args.checkpoint + '-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir(parents=True)
    jobs = [('v1-gates', ['scripts/check_review_repairs.py']),
            ('semantics', [str(ROOT/'diagnostics/original-v1/reproduce_semantic_residuals.py'), '--project', str(ROOT), '--out', str(out/'semantics')]),
            ('contracts', [str(ROOT/'diagnostics/original-v1/reproduce_contract_audit.py'), '--project', str(ROOT), '--out', str(out/'contracts')])]
    if args.checkpoint == 'B':
        jobs.append(('v2', ['scripts/check_v2.py']))
    commands = []
    for name, command in jobs:
        argv = [sys.executable, '-X', 'utf8', *command]
        p = subprocess.run(argv, cwd=ROOT, env={**os.environ, 'PYTHONUTF8':'1'}, capture_output=True, encoding='utf-8', timeout=120)
        (out/(name+'.stdout.txt')).write_bytes(p.stdout.encode('utf-8'))
        (out/(name+'.stderr.txt')).write_bytes(p.stderr.encode('utf-8'))
        commands.append({'argv':argv,'cwd':str(ROOT),'exit':p.returncode})
        write_json(out/'commands.json', commands)
        print(name, p.returncode)
        if p.returncode:
            raise RuntimeError('Checkpoint command failed')
    rows = read_json(out/'semantics/observations.json', 2000000)['observations']
    assert len(rows) == 10
    assert all(not r['target_still_asserted_known'] for r in rows)
    assert all(r['status']=='ready_for_review' for r in rows if r['target']=='control')
    rows = read_json(out/'contracts/summary.json', 2000000)['probes']
    assert len(rows)==9
    assert all(not r.get('invalid_retention_gap_observed',False) and not r.get('uncaught_exception_observed',False) for r in rows)
    assert not rows[-1]['invalid_output_record']
    print('Evidence:', out)


if __name__ == '__main__':
    main()
