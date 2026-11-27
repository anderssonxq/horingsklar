"""Idempotent dependency/assets setup then ordinary website; never inference."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.download_prototype import prepare_assets


def dependencies(offline=False):
    requirements=ROOT/'requirements.txt'
    fingerprint=hashlib.sha256(requirements.read_bytes()).hexdigest()
    receipt=ROOT/'.venv/horingsklar-dependencies.json'
    previous=json.loads(receipt.read_bytes()) if receipt.exists() else None
    probe="import pypdf; assert pypdf.__version__=='7.1.0'; from zoneinfo import ZoneInfo; ZoneInfo('Europe/Oslo')"
    healthy=subprocess.run([sys.executable,'-c',probe],capture_output=True).returncode==0
    if not healthy or previous and previous['requirements_sha256']!=fingerprint:
        command=[sys.executable,'-m','pip','install','--disable-pip-version-check','--retries','0','--timeout','30','-r',str(requirements)]
        if offline:command+=['--no-index','--find-links',str(ROOT/'tmp/cache/wheels')]
        if subprocess.run(command).returncode:raise RuntimeError('Dependency installation failed. Check internet/pip access (offline mode needs wheels in tmp/cache/wheels), then rerun the same command. No ready marker was written.')
    else:print('Reusing healthy declared dependencies.',flush=True)
    if subprocess.run([sys.executable,'-m','pip','check']).returncode:raise RuntimeError('Dependency consistency check failed; existing environment preserved.')
    if subprocess.run([sys.executable,'-c',probe]).returncode:raise RuntimeError('Declared dependencies are not usable; setup is incomplete.')
    receipt.write_text(json.dumps({'requirements_sha256':fingerprint,'python':sys.version.split()[0]}),encoding='utf-8')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--backend',choices=('auto','vulkan','cpu'),default='auto');p.add_argument('--cpu',action='store_true')
    p.add_argument('--device');p.add_argument('--port',type=int,default=8501)
    p.add_argument('--asset-cache',type=Path);p.add_argument('--offline',action='store_true');p.add_argument('--setup-only',action='store_true')
    p.add_argument('--development',action='store_true');p.add_argument('--open-browser',action='store_true')
    args=p.parse_args();backend='cpu' if args.cpu else args.backend
    try:
        if args.device and backend=='cpu':raise RuntimeError('--device is only applicable to Vulkan; omit it for CPU.')
        if not 0<args.port<65536:raise RuntimeError('Use a port from 1 to 65535.')
        if not args.setup_only:
            with socket.socket() as sock:
                if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
                try:sock.bind(('127.0.0.1',args.port))
                except OSError:raise RuntimeError(f'Port {args.port} is occupied. Reuse the existing Høringsklar URL, or choose --port with a free number. No process was stopped.')
        dependencies(args.offline)
        prepare_assets(ROOT,cpu_only=backend=='cpu',cache=args.asset_cache,offline=args.offline)
        print('Setup verified. Model loads only after a deliberate analysis action; no generation has been sent.',flush=True)
        if args.setup_only:return 0
        command=[sys.executable,'-X','utf8','-m','horingsklar.product_web','--port',str(args.port),'--backend',backend]
        if args.device:command+=['--device',args.device]
        if args.development:command+=['--development']
        if args.open_browser:command+=['--open-browser']
        return subprocess.run(command,cwd=ROOT).returncode
    except (RuntimeError,OSError,ValueError) as exc:
        print('SETUP ERROR: '+str(exc),file=sys.stderr);return 1
    except KeyboardInterrupt:
        print('Høringsklar stopped by the operator.',flush=True);return 0


if __name__=='__main__':raise SystemExit(main())
