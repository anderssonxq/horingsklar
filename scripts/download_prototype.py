"""Host-operated pinned downloads; never executes a runtime or sends inference."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def download(url,path,expected=None,expected_bytes=None,*,cached=None,offline=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        print('Verifying '+path.name+' …',flush=True)
        if expected and digest(path)!=expected:raise RuntimeError('Existing file differs; preserved: '+str(path))
        if expected_bytes and path.stat().st_size!=expected_bytes:raise RuntimeError('Existing file size differs; preserved: '+str(path))
        print('Reusing verified '+str(path),flush=True);return
    if cached is not None and cached.is_file():
        print('Verifying cache '+cached.name+' …',flush=True)
        cache_size=cached.stat().st_size;cache_hash=digest(cached)
        if expected and cache_hash!=expected:raise RuntimeError('Cache hash mismatch; cache and destination preserved: '+str(cached))
        if expected_bytes and cache_size!=expected_bytes:raise RuntimeError('Cache size mismatch; preserved: '+str(cached))
        print(('Copying verified cache ' if expected else 'Copying cached metadata ')+str(cached),flush=True)
        # Explicit reuse is a copy, never a link or modification of the source.
        # Each attempt exclusively owns its staging file. An interruption never
        # exposes a partial final asset or touches another attempt's temporary file.
        fd,name=tempfile.mkstemp(prefix='.'+path.name+'.cache-copy-',suffix='.part',dir=path.parent)
        staging=Path(name)
        total=0;last=0
        try:
            with os.fdopen(fd,'wb') as target,cached.open('rb') as source:
                for chunk in iter(lambda:source.read(1024*1024),b''):
                    target.write(chunk);total+=len(chunk)
                    if time.monotonic()-last>=2:
                        print(f'{path.name}: copied {total/1024**2:.1f} / {cache_size/1024**2:.1f} MiB',flush=True);last=time.monotonic()
            if staging.stat().st_size!=cache_size or digest(staging)!=cache_hash:
                raise RuntimeError('Copied cache size/hash mismatch; final asset not created. Retry after checking the source cache.')
            if os.name=='nt':staging.rename(path)  # Windows rename refuses an existing destination.
            else:os.link(staging,path)  # Exclusive promotion of our copy; never link the source cache.
        finally:staging.unlink(missing_ok=True)
        return
    if offline:raise RuntimeError('Offline asset missing: '+str(path)+'. Provide --asset-cache with the verified project layout, or rerun online.')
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


def prepare_assets(root=ROOT,*,cpu_only=False,cache=None,offline=False):
    root=Path(root);cache=Path(cache).resolve() if cache else None
    pins=json.loads((root/'config/prototype-model.json').read_bytes());model=pins['model'];runtime=pins['runtime']
    required=model['bytes'] if not (root/'model-assets/prototype'/model['file']).exists() else 0
    required+=1_000_000_000  # environment, runtime archives/extraction, temp headroom
    print(f'Model: {model["bytes"]:,} bytes (5.03 GB). Runtime downloads: up to 200 MB each. Free-space requirement now: {required/1e9:.2f} GB.',flush=True)
    if shutil.disk_usage(root).free<required:raise RuntimeError(f'Need {required/1e9:.2f} GB free on the project drive; nothing deleted.')
    def obtain(url,relative,expected=None,size=None,cache_relative=None):
        cached=cache/(cache_relative or relative) if cache else None
        download(url,root/relative,expected,size,cached=cached,offline=offline)
    obtain(model['url'],Path('model-assets/prototype')/model['file'],model['sha256'],model['bytes'])
    if not cpu_only:obtain(runtime['vulkan_url'],Path('runtime-assets/prototype')/runtime['vulkan_file'],runtime['vulkan_sha256'])
    old=root/'runtime-assets/task001'/runtime['cpu_file']
    if old.exists():
        if digest(old)!=runtime['cpu_sha256']:raise RuntimeError('Existing historical CPU archive differs; preserved.')
        print('Reusing verified historical CPU archive.',flush=True)
    else:
        relative=Path('runtime-assets/prototype')/runtime['cpu_file']
        cache_relative=relative
        if cache and not (cache/relative).is_file() and (cache/'runtime-assets/task001'/runtime['cpu_file']).is_file():
            cache_relative=Path('runtime-assets/task001')/runtime['cpu_file']
        obtain(runtime['cpu_url'],relative,runtime['cpu_sha256'],cache_relative=cache_relative)
    base='https://huggingface.co/Qwen/Qwen3-8B-GGUF/resolve/'+model['revision']+'/'
    for name in ('LICENSE','README.md'):obtain(base+name,Path('model-assets/prototype')/name)
    if 'Apache License' not in (root/'model-assets/prototype/LICENSE').read_text(encoding='utf-8'):raise RuntimeError('Apache licence metadata unavailable; preserved.')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--cpu-only',action='store_true');parser.add_argument('--asset-cache',type=Path)
    parser.add_argument('--offline',action='store_true');args=parser.parse_args()
    prepare_assets(cpu_only=args.cpu_only,cache=args.asset_cache,offline=args.offline)
    print('Verified downloads ready. No generation sent. Launch: .\\start-horingsklar.cmd',flush=True)


if __name__=='__main__':main()
