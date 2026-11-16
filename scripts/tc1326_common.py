"""Task-owned collection receipts for the stopped synthetic deck-puzzle job."""
import os
import sys
sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
             'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import ast
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/tc1326'
R = ROOT / 'results/tccollect_1326_20261116'
OLD = ROOT / 'results/tctime_1298_20261111'
SOURCE = Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-tctime_1298/results/tctime_1298/generated')
COPIED = ROOT / 'results/tctime_1298/generated'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
SELECTED = ('fresh_0_en_plant', 'fresh_2_fi_plant', 'fresh_3_fi_plant')
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
for directory in (G, G / 'tmp', G / 'cache', R):
    directory.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G / 'tmp'), TMP=str(G / 'tmp'), TEMP=str(G / 'tmp'),
                  XDG_CACHE_HOME=str(G / 'cache'), PYTHONDONTWRITEBYTECODE='1')

def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def read(path):
    return json.loads(Path(path).read_text())

def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = G / 'tmp' / ('atomic_' + hashlib.sha256(str(path).encode()).hexdigest())
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False,
                              allow_nan=False) + '\n')
    os.replace(tmp, path)

def pin(path):
    path = Path(path)
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def clock(stage, launch=False, **extra):
    start = read(R / 'START.json')
    # Apple's system Python 3.9 uses a process-local monotonic origin; Python
    # 3.12 uses the machine-wide origin. Use explicit raw awake uptime across
    # interpreters, retaining the original UTC start and the correction receipt.
    anchor = read(R / 'CLOCK_ANCHOR.json') if (R / 'CLOCK_ANCHOR.json').exists() else None
    elapsed = (time.clock_gettime(time.CLOCK_UPTIME_RAW) - anchor['raw_uptime_start']
               if anchor else time.monotonic() - start['monotonic_start'])
    free = shutil.disk_usage(ROOT).free
    row = dict(utc=utc(), stage=stage, awake_seconds=elapsed, free_bytes=free, **extra)
    with (R / 'CLOCK.jsonl').open('a') as handle:
        handle.write(json.dumps(row) + '\n')
    assert 0 <= elapsed < 7200, 'TWO_HOUR_AWAKE_LIMIT'
    if launch:
        assert free >= 6 * 1024 ** 3, 'DISK_BELOW_6_GIB'
    return row

def checkpoint(stage, **extra):
    row = clock('checkpoint_' + stage, **extra)
    with (R / 'CHECKPOINTS.jsonl').open('a') as handle:
        handle.write(json.dumps(row) + '\n')

def defs(path, names, namespace):
    nodes = [n for n in ast.parse(Path(path).read_text()).body
             if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), namespace)

def manifest(base):
    # Only the explicitly authorized 58 MB job subtree (or its task-owned copy).
    return [dict(path=str(p.relative_to(base)), bytes=p.stat().st_size,
                 sha256=hashlib.sha256(p.read_bytes()).hexdigest())
            for p in sorted(base.rglob('*')) if p.is_file()]
