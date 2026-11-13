"""User-operated copy/verify to D:. Never deletes the source or launches inference.

Run in ordinary PowerShell. This Codex session cannot write outside C:\\Users\\Brage.
Keep the source until Codex has been reopened at the destination and verified it.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

SOURCE = Path(__file__).resolve().parents[1]
DESTINATION = Path('D:/Projects/horingsklar')
OWNER = Path('tmp/relocation/owner.json')


def digest(path):
    h = hashlib.sha256()
    before = path.stat()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            h.update(chunk)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise RuntimeError('File changed during verification: ' + str(path))
    return {'bytes': after.st_size, 'sha256': h.hexdigest()}


def snapshot(root):
    files = {}
    for directory, directories, names in os.walk(root, followlinks=False):
        for name in directories + names:
            path = Path(directory) / name
            attributes = getattr(path.stat(follow_symlinks=False), 'st_file_attributes', 0)
            if path.is_symlink() or attributes & 0x400:
                raise RuntimeError('Reparse point needs manual inspection: ' + str(path))
        for name in names:
            path = Path(directory) / name
            files[path.relative_to(root).as_posix()] = digest(path)
    return files


def copy_verified(source, destination, files):
    for number, (name, expected) in enumerate(files.items(), 1):
        src = source / name
        dst = destination / name
        if not dst.resolve().is_relative_to(destination.resolve()):
            raise RuntimeError('Destination path escapes checkout: ' + name)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            if dst.is_symlink() or digest(dst) != expected:
                raise RuntimeError('Differing destination preserved: ' + str(dst))
        else:
            shutil.copy2(src, dst)
            if digest(dst) != expected:
                raise RuntimeError('Copy verification failed: ' + name)
        if number % 1000 == 0:
            print('Verified copied files:', number, flush=True)


def git_state(root):
    env = {**os.environ, 'GIT_OPTIONAL_LOCKS': '0'}
    commands = [('head', ['rev-parse', 'HEAD']),
                ('branch', ['branch', '--show-current']),
                ('refs', ['for-each-ref', '--format=%(refname) %(objectname)']),
                ('remotes', ['remote', '-v']),
                ('status', ['status', '--porcelain=v1', '-z'])]
    result = {}
    for key, args in commands:
        p = subprocess.run(['git', '-C', str(root), *args], env=env,
                           capture_output=True, timeout=30, check=True)
        result[key] = p.stdout.decode('utf-8')
    return result


def local_environment(destination):
    env = dict(os.environ)
    directories = {'TEMP': 'tmp/temp', 'TMP': 'tmp/temp',
                   'PIP_CACHE_DIR': 'tmp/cache/pip', 'HF_HOME': 'tmp/cache/huggingface',
                   'XDG_CACHE_HOME': 'tmp/cache', 'PYTHONPYCACHEPREFIX': 'tmp/cache/pycache'}
    for key, relative in directories.items():
        path = destination / relative
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    env['PYTHONPATH'] = str(destination)
    return env


def recreate_environment(destination, env):
    old = destination / 'tmp/relocation/copied-venv'
    venv = destination / '.venv'
    if not old.exists():
        if not venv.is_dir():
            raise RuntimeError('Expected copied .venv is missing; source untouched.')
        venv.rename(old)
    cfg = dict(line.split(' = ', 1) for line in
               (old / 'pyvenv.cfg').read_text(encoding='utf-8').splitlines() if ' = ' in line)
    base = Path(cfg['executable'])
    if not base.is_file() or base.resolve().is_relative_to(SOURCE.resolve()):
        raise RuntimeError('Compatible base Python is unavailable; source preserved.')
    subprocess.run([str(base), '-m', 'venv', str(venv)], env=env,
                   cwd=destination, timeout=120, check=True)
    # The sole Windows dependency is reused byte-for-byte from the verified
    # copied environment. No online install and no managed Python changes.
    packages = old / 'Lib/site-packages'
    target = venv / 'Lib/site-packages'
    metadata = list(packages.glob('tzdata-*.dist-info'))
    if len(metadata) != 1 or not (packages / 'tzdata').is_dir():
        raise RuntimeError('Expected installed tzdata package/metadata not found.')
    for folder in [packages / 'tzdata', metadata[0]]:
        files = snapshot(folder)
        copy_verified(folder, target / folder.name, files)
    python = venv / 'Scripts/python.exe'
    subprocess.run([str(python), '-X', 'utf8', '-m', 'pip', 'check'],
                   env=env, cwd=destination, timeout=30, check=True)
    check = ('import horingsklar, pathlib, importlib.metadata; '
             'from zoneinfo import ZoneInfo; '
             'print(pathlib.Path(horingsklar.__file__).resolve()); '
             'print("tzdata", importlib.metadata.version("tzdata")); '
             'print(ZoneInfo("Europe/Oslo"))')
    subprocess.run([str(python), '-X', 'utf8', '-c', check], env=env,
                   cwd=destination, timeout=30, check=True)
    return python


def check_app(destination, python, env):
    # Use the owned launcher job and an OS-chosen loopback port. This sends NO
    # analysis/completion and never opens a browser or loads model weights.
    sys.path.insert(0, str(destination))
    from horingsklar.owned_process import OwnedProcess
    logs = destination / 'tmp/relocation' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    logs.mkdir(parents=True)
    process = OwnedProcess([str(python), '-X', 'utf8', '-m', 'horingsklar.product_web', '--port', '0'],
                           logs / 'stdout.txt', logs / 'stderr.txt', env)
    try:
        import re
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError('Destination app startup failed; see ' + str(logs))
            match = re.search(r'http://127\.0\.0\.1:(\d+)',
                              (logs / 'stdout.txt').read_text(encoding='utf-8', errors='replace'))
            if match:
                with urllib.request.urlopen(match[0] + '/health', timeout=3) as response:
                    if json.load(response).get('status') != 'ok':
                        raise RuntimeError('Destination health check failed.')
                print('Destination app health OK:', match[0], flush=True)
                return
            time.sleep(.1)
        raise RuntimeError('Destination startup deadline reached.')
    finally:
        process.close()
        if not process.cleanup_verified:
            raise RuntimeError('Destination test-process cleanup not verified.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, default=DESTINATION)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    destination = args.destination.resolve()
    source = SOURCE.resolve()
    if destination == source or destination.is_relative_to(source) or source.is_relative_to(destination):
        raise RuntimeError('Source and destination must be separate checkouts.')
    ownership = {'source': str(source), 'destination': str(destination), 'kind': 'horingsklar-copy-not-delete-v1'}
    if destination.exists() and any(destination.iterdir()):
        if not args.resume or not (destination / OWNER).is_file() or json.loads((destination / OWNER).read_bytes()) != ownership:
            raise RuntimeError('Nonempty destination preserved. Inspect it before choosing --resume.')
    else:
        (destination / OWNER).parent.mkdir(parents=True, exist_ok=True)
        (destination / OWNER).write_text(json.dumps(ownership, indent=2), encoding='utf-8')
    if (source / OWNER).exists():
        raise RuntimeError('Source contains relocation ownership marker; inspect before another move.')
    # A running app could write journals/run outputs during the copy. Only use
    # its authenticated shutdown endpoint; never kill processes by generic name.
    try:
        urllib.request.urlopen('http://127.0.0.1:8501/health', timeout=2)
    except urllib.error.URLError:
        pass
    else:
        raise RuntimeError('Port8501 is active. Stop Høringsklar gracefully before copying.')
    before_free = shutil.disk_usage(source).free
    original_git = git_state(source)
    print('Hashing complete source including .git, ignored assets and journals...', flush=True)
    files = snapshot(source)
    needed = sum(record['bytes'] for record in files.values())
    if shutil.disk_usage(destination).free < needed + 1_000_000_000:
        raise RuntimeError('Destination lacks space; nothing deleted.')
    print(f'Copying/verifying {len(files)} files, {needed:,} bytes. Source will NOT be deleted.', flush=True)
    copy_verified(source, destination, files)
    # A new helper-generated ownership marker is the only pre-verification extra.
    copied = snapshot(destination)
    copied.pop(OWNER.as_posix())
    if copied != files or snapshot(source) != files:
        raise RuntimeError('Source changed or copy differs; preserve both and inspect.')
    if git_state(destination) != original_git:
        raise RuntimeError('Git state differs; preserve both and inspect.')
    pins = json.loads((destination / 'config/prototype-model.json').read_bytes())
    for path, expected in [
        (destination / 'model-assets/prototype' / pins['model']['file'], pins['model']['sha256']),
        (destination / 'runtime-assets/prototype' / pins['runtime']['vulkan_file'], pins['runtime']['vulkan_sha256']),
    ]:
        if digest(path)['sha256'] != expected:
            raise RuntimeError('Pinned asset mismatch; preserve both: ' + str(path))
    env = local_environment(destination)
    python = recreate_environment(destination, env)
    check_app(destination, python, env)
    if snapshot(source) != files or git_state(source) != original_git:
        raise RuntimeError('Source changed since copy. Do not remove it.')
    receipt = {'source': str(source), 'destination': str(destination), 'source_git': original_git,
               'copied_files': len(files), 'copied_bytes': needed, 'source_free_before': before_free,
               'source_free_after': shutil.disk_usage(source).free, 'source_deleted': False,
               'environment_recreated': True, 'destination_health': 'ok', 'model_requests': 0}
    (destination / 'tmp/relocation/source-files.json').write_text(json.dumps(files), encoding='utf-8')
    (destination / 'tmp/relocation/receipt.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    note = ('Reopen Codex at D:\\Projects\\horingsklar. Read AGENTS.md, docs/RELOCATION.md and this receipt.\n'
            'Verify actual D: write access, Git/local changes, environment and source-files hashes before C: cleanup.\n'
            'C: source still exists intentionally: the previous session could not adopt D:.\n'
            'Then remove only the verified old checkout; recheck for source changes first.\n'
            'Continue issue#2 and existing PR#3 on feature/working-prototype. Merge fetched teammate branch normally.\n'
            'Run actual Qwen3 examples in development mode; preserve both journals and the ONE20-request allowance.\n'
            'No real prototype reservation/request has occurred in the relocation helper. Never reset journals.\n')
    (destination / 'tmp/relocation/CONTINUE.txt').write_text(note, encoding='utf-8')
    print('COPY VERIFIED. D: environment/import/health passed. No inference sent.', flush=True)
    print('C: is NOT deleted: reopen Codex at the D: project before final verification/cleanup.', flush=True)
    print('Continuation: ' + str(destination / 'tmp/relocation/CONTINUE.txt'), flush=True)


if __name__ == '__main__':
    main()
