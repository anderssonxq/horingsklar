"""Host-operated pinned downloads; never executes a runtime or sends inference."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def download(url,path,expected=None,expected_bytes=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        if expected and digest(path)!=expected:raise RuntimeError('Existing file differs; preserved: '+str(path))
        print('Reusing '+str(path),flush=True);return
    partial=path.with_name(path.name+'.part');offset=partial.stat().st_size if partial.exists() else 0
    request=urllib.request.Request(url,headers={'Range':'bytes='+str(offset)+'-'} if offset else {})
    with urllib.request.urlopen(request,timeout=30) as response:
        if offset and (response.status!=206 or not response.headers.get('Content-Range','').startswith('bytes '+str(offset)+'-')):
            raise RuntimeError('Server did not confirm exact resume range; partial preserved.')
        maximum=expected_bytes or (200_000_000 if expected else 1_000_000)
        total=offset;started=time.monotonic();last=0
        with partial.open('ab' if offset else 'xb') as target:
            while True:
                chunk=response.read(1024*1024)
                if not chunk:break
                total+=len(chunk)
                if total>maximum:raise RuntimeError('Download exceeds expected byte bound; partial preserved.')
                target.write(chunk)
                if time.monotonic()-last>=2:
                    print(f'{path.name}: {total/1024**2:.1f} MiB / {maximum/1024**2:.1f} MiB',flush=True);last=time.monotonic()
                if time.monotonic()-started>7200:raise RuntimeError('Download deadline; partial preserved.')
    if expected_bytes and total!=expected_bytes:raise RuntimeError('Unexpected size; partial preserved.')
    if expected and digest(partial)!=expected:raise RuntimeError('Hash mismatch; partial preserved.')
    partial.rename(path)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--cpu-only',action='store_true');args=parser.parse_args()
    pins=json.loads((ROOT/'config/prototype-model.json').read_bytes());model=pins['model'];runtime=pins['runtime']
    if shutil.disk_usage(ROOT).free<model['bytes']+1_000_000_000 and not (ROOT/'model-assets/prototype'/model['file']).exists():
        raise RuntimeError('At least 6 GB free disk required; nothing deleted.')
    download(model['url'],ROOT/'model-assets/prototype'/model['file'],model['sha256'],model['bytes'])
    if not args.cpu_only:download(runtime['vulkan_url'],ROOT/'runtime-assets/prototype'/runtime['vulkan_file'],runtime['vulkan_sha256'],None)
    old=ROOT/'runtime-assets/task001'/runtime['cpu_file']
    if not old.exists():download(runtime['cpu_url'],ROOT/'runtime-assets/prototype'/runtime['cpu_file'],runtime['cpu_sha256'],None)
    base='https://huggingface.co/Qwen/Qwen3-8B-GGUF/resolve/'+model['revision']+'/'
    for name in ('LICENSE','README.md'):download(base+name,ROOT/'model-assets/prototype'/name)
    print('Verified downloads ready. No generation sent. Launch: .\\start-horingsklar.cmd',flush=True)


if __name__=='__main__':main()
