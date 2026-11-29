"""Session-only product caches/temp paths; never changes Windows profile settings."""
import os
import sys
import tempfile
from .common import PROJECT_ROOT


def configure(root=PROJECT_ROOT):
    paths = {'TEMP': 'tmp/temp', 'TMP': 'tmp/temp',
             'PIP_CACHE_DIR': 'tmp/cache/pip', 'HF_HOME': 'tmp/cache/huggingface',
             'XDG_CACHE_HOME': 'tmp/cache', 'PYTHONPYCACHEPREFIX': 'tmp/cache/pycache'}
    for variable, relative in paths.items():
        directory = root / relative
        directory.mkdir(parents=True, exist_ok=True)
        os.environ[variable] = str(directory)
    tempfile.tempdir = os.environ['TEMP']
    sys.pycache_prefix = os.environ['PYTHONPYCACHEPREFIX']
