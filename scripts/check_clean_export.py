"""Run the checkpoint command from a clean local Git tree export, without assets."""
import argparse
import io
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser();p.add_argument('--tree',default='HEAD');args=p.parse_args()
    archive=subprocess.check_output(['git','archive','--format=zip',args.tree],cwd=ROOT)
    (ROOT/'tmp').mkdir(exist_ok=True)
    out=ROOT/'runs'/('clean-export-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));out.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as temporary:
        parent=Path(temporary); project=parent/'checkout';project.mkdir()
        z=zipfile.ZipFile(io.BytesIO(archive))
        for name in z.namelist():
            assert (project/name).resolve().is_relative_to(project.resolve())
        z.extractall(project)
        assert not (parent/'reproduce_semantic_residuals.py').exists()
        assert not (parent/'reproduce_contract_audit.py').exists()
        argv=[sys.executable,'-X','utf8','scripts/check_checkpoints.py','B']
        process=subprocess.run(argv,cwd=project,env={**os.environ,'PYTHONUTF8':'1'},capture_output=True,encoding='utf-8',timeout=180)
        (out/'stdout.txt').write_bytes(process.stdout.encode());(out/'stderr.txt').write_bytes(process.stderr.encode())
        # Retain nested command logs and summaries, not the temporary checkout.
        selected=[]
        for path in (project/'runs').rglob('*'):
            if path.is_file() and (path.name in ('commands.json','summary.json','observations.json','review_observations.json') or path.suffix=='.txt'):
                dest=out/'execution'/path.relative_to(project/'runs');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(path.read_bytes());selected.append(str(dest.relative_to(out)))
        record={'tree':args.tree,'argv':argv,'cwd':str(project),'exit_code':process.returncode,'no_parent_diagnostics':True,'retained_logs':len(selected),'model_calls':0}
        (out/'check.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
        print(json.dumps({'evidence':str(out),**record}))
        if process.returncode:raise RuntimeError('Clean export failed; inspect retained logs')


if __name__=='__main__':main()
