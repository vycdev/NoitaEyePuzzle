"""Step197 local clocks/IO. All numerical work is one-threaded."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
import datetime
import hashlib
import importlib.util
import json
import time
from pathlib import Path
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]

def save(name, value):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n')

def clock(stage):
    start = json.loads((ROOT/'START.json').read_text())
    elapsed = time.monotonic()-start['monotonic']
    row = dict(stage=stage, utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               awake_seconds=elapsed, remaining_seconds=start['cap_seconds']-elapsed)
    with (ROOT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    if elapsed >= start['cap_seconds']: raise RuntimeError('hard awake cap')
    return row

def load(path, name):
    spec=importlib.util.spec_from_file_location(name, REPO/path)
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module

def canon(seq):
    names={}
    return tuple(names.setdefault(v,len(names)) for v in seq)

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
