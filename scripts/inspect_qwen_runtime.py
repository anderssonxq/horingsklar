"""Pinned asset inspection and safe extraction. No model loading or generation."""
import json
import os
import platform
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from horingsklar.common import canonical,read_json,sha
from horingsklar.model_dev import hash_asset


def main():
    out=ROOT/'runs'/('runtime-inspection-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir(parents=True)
    pins=read_json(ROOT/'reviews/d6f933e/RUNTIME_PINS.json')
    report={'pins':pins,'assets':[],'commands':[],'completion_requests':0}
    def save(): (out/'inspection.json').write_bytes(canonical(report))
    for kind,folder,key in [('model','model-assets','file'),('runtime','runtime-assets','asset')]:
        path=ROOT/folder/'task001'/pins[kind][key]
        entry={'kind':kind,'relative_path':path.relative_to(ROOT).as_posix(),
               'bytes':path.stat().st_size,'sha256':hash_asset(path)}
        entry['verified']=entry['sha256']==pins[kind]['sha256']
        report['assets'].append(entry);save()
        if not entry['verified']:raise RuntimeError('Pinned asset mismatch; do not execute')
    receipt=ROOT/'runtime-assets/task001/download-receipt.json'
    # Host PowerShell Set-Content emits a BOM. Preserve bytes; decode only the view.
    entries=json.loads(receipt.read_bytes().decode('utf-8-sig'))
    report['original_download_receipt_sha256']=hash_asset(receipt)
    report['downloads']=[]
    for entry in entries:
        path=Path(entry['path'])
        if not path.resolve().is_relative_to(ROOT.resolve()):raise RuntimeError('Receipt path outside project')
        actual=hash_asset(path)
        if actual!=entry['sha256'] or path.stat().st_size!=entry['bytes']:raise RuntimeError('Receipt differs')
        parts=urlsplit(entry.get('final_url',''))
        report['downloads'].append({**{k:entry[k] for k in ('requested_url','bytes','sha256')},
            'relative_path':path.relative_to(ROOT).as_posix(),
            'final_url_without_query':urlunsplit((parts.scheme,parts.netloc,parts.path,'','')),
            'final_url_sha256':sha(entry.get('final_url','').encode()),
            'query_redacted':bool(parts.query),'receipt_verified':True})
    target=ROOT/'runtime-assets/task001/extracted'
    members=[];seen=set()
    with zipfile.ZipFile(ROOT/'runtime-assets/task001'/pins['runtime']['asset']) as archive:
        if archive.testzip() is not None:raise RuntimeError('Archive CRC failure')
        for info in archive.infolist():
            name=info.filename
            dest=target/name
            if ('\\' in name or ':' in name or not dest.resolve().is_relative_to(target.resolve())
                    or name.casefold() in seen or (info.external_attr>>16)&0o170000==0o120000):
                raise RuntimeError('Unsafe archive member')
            seen.add(name.casefold())
            if info.is_dir():continue
            if info.file_size>200_000_000:raise RuntimeError('Oversized member')
            raw=archive.read(info)
            members.append({'path':name,'bytes':len(raw),'sha256':sha(raw)})
            if dest.exists():
                if dest.is_symlink() or dest.read_bytes()!=raw:raise RuntimeError('Existing extraction differs; preserved')
            else:
                dest.parent.mkdir(parents=True,exist_ok=True)
                with dest.open('xb') as stream:stream.write(raw)
    report['archive_members']=members
    for relative,expected in [('model-assets/task001/LICENSE','Apache License'),('runtime-assets/task001/LICENSE','MIT License')]:
        content=(ROOT/relative).read_text(encoding='utf-8')
        if expected not in content:raise RuntimeError('Unrecognized licence')
    report['licences_inspected']=['Apache-2.0 model','MIT runtime']
    exe=target/'llama-server.exe'
    report['server_sha256']=hash_asset(exe)
    report['host']={'os':platform.platform(),'machine':platform.machine(),'cpu':platform.processor(),
                    'logical_cpu_count':os.cpu_count(),'python':platform.python_version(),
                    'free_disk_bytes':shutil.disk_usage(ROOT).free}
    save()
    for flag in ('--version','--help'):
        argv=[str(exe),flag]
        try:
            p=subprocess.run(argv,cwd=target,capture_output=True,timeout=15)
            (out/(flag[2:]+'.stdout.txt')).write_bytes(p.stdout)
            (out/(flag[2:]+'.stderr.txt')).write_bytes(p.stderr)
            report['commands'].append({'argv':argv,'exit':p.returncode})
            save()
            if p.returncode:raise RuntimeError('Runtime inspection failed')
            if flag=='--version' and b'build 12110, commit cd959bae9' not in p.stdout+p.stderr:
                raise RuntimeError('Runtime version mismatch')
            if flag=='--help':
                verified=target.parent/'verified-help.txt'
                if verified.exists() and verified.read_bytes()!=p.stdout:raise RuntimeError('Existing help differs')
                if not verified.exists():verified.write_bytes(p.stdout)
        except OSError as exc:
            report['commands'].append({'argv':argv,'error_type':type(exc).__name__,'winerror':getattr(exc,'winerror',None)})
            save();raise
    print(json.dumps({'evidence':str(out),'assets_verified':True,'completion_requests':0}))


if __name__=='__main__':main()
