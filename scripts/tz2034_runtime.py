"""Task-local clock, custody and checkpoints for Noita puzzle step 2034."""

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tiesize_2034_20261128'
WORK = OUT / 'generated'


def configure():
    temp = WORK / 'tmp'
    temp.mkdir(parents=True, exist_ok=True)
    for name in ('TMPDIR', 'TMP', 'TEMP', 'XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX'):
        os.environ[name] = str(temp)
    for library in ('OMP', 'OPENBLAS', 'VECLIB_MAXIMUM', 'MKL', 'NUMEXPR', 'BLIS'):
        os.environ[f'{library}_NUM_THREADS' if library != 'VECLIB_MAXIMUM'
                   else 'VECLIB_MAXIMUM_THREADS'] = '1'


def read(path):
    return json.loads(path.read_bytes())


def pin(path):
    content = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                bytes=len(content), sha256=sha256(content).hexdigest())


def verified_json(spec, decode=True):
    path = ROOT / spec['path']
    assert pin(path) == spec, path
    return read(path) if decode else None


def write(path, data, compact=False):
    assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = WORK / f'.{path.name}.writing'
    temp.write_text(json.dumps(data, indent=None if compact else 2,
                               sort_keys=True, allow_nan=False) + '\n')
    temp.replace(path)


def elapsed():
    start = read(OUT / 'START.json')
    return clock_gettime(CLOCK_UPTIME_RAW) - start['uptime_at_start']


def remaining(reserve=90):
    seconds = read(OUT / 'START.json')['hard_awake_s'] - elapsed() - reserve
    if seconds <= 0:
        raise TimeoutError('Step 2034 reached its awake allowance less the closeout reserve')
    return seconds


def checkpoint(name, **data):
    remaining(0)
    time_fields = dict(utc=datetime.now(timezone.utc).isoformat(), awake_s=round(elapsed(), 3))
    write(OUT / f'{name}.json', dict(time_fields, **data))
    print(name, data.get('status', ''), f"{time_fields['awake_s']:.3f}s awake", flush=True)
