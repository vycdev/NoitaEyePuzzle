"""Step933 administrative paths, clocks and single-worker accounting."""
import os
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/c1k1_eye_run_20261102'
G = R / 'generated'
F = ROOT / 'results/c1k1_keygate_20261102'
for name in ['tmp', 'cache', 'books']:
    (G / name).mkdir(parents=True, exist_ok=True)
for name in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
             'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS']:
    os.environ[name] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'),
                  PYTHONDONTWRITEBYTECODE='1', PYTHONPYCACHEPREFIX=str(G/'cache'))
sys.dont_write_bytecode = True
import datetime
import hashlib
import json
import time
import collections
import math
import random
import re
L=[98,102,117,101,136,123,118,119,113]
OFF=[sum(L[:i]) for i in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20]
ABC='abcdefghijklmnopqrstuvwxyz '
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else
       9 if i in (4,6,7,8) and j in (4,6,7,8) else 5)
      for i in range(9) for j in range(i+1,9)]
def flatten(a):return sum(a,[])
def split(a):return [list(a[o:o+n]) for o,n in zip(OFF,L)]
def validate_framing(a):
    assert list(map(len,a))==L
    for i,j,n in TREE:assert a[i][:n]==a[j][:n] and a[i][n]!=a[j][n]
START = datetime.datetime.fromisoformat('2026-11-02T19:37:00+00:00')
def read(p): return json.loads(Path(p).read_text())
def write(p, x): Path(p).write_text(json.dumps(x, sort_keys=True, indent=2, allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def checkpoint(stage, **kw):
    now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds()
    assert 0 <= elapsed < 10800, 'three-hour measured-awake limit'
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,monotonic=time.monotonic(),**kw)
    with (R/'CLOCK.jsonl').open('a') as f: f.write(canon(row)+'\n')
    print(canon(row),flush=True)
    return row
def charge(stage, seconds, **kw):
    p=R/'MACHINE.jsonl'
    used=sum(json.loads(s)['seconds'] for s in p.read_text().splitlines()) if p.exists() else 0
    assert used+seconds <= 2700, '45 machine-minute limit'
    row=dict(stage=stage,seconds=seconds,total_seconds=used+seconds,**kw)
    with p.open('a') as f: f.write(canon(row)+'\n')
    return row
