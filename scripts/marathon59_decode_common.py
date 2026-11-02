"""Step927 owned paths, explicit allowlist, clocks and single-worker receipts."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/marathon59_decode_20261102'
G = R / 'generated'
for name in ['tmp', 'cache', 'books', 'inputs', 'answers', 'outputs', 'controls']:
    (G / name).mkdir(parents=True, exist_ok=True)
for name in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
             'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS']:
    os.environ[name] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'),
                  PYTHONDONTWRITEBYTECODE='1', PYTHONPYCACHEPREFIX=str(G/'cache'))
sys.dont_write_bytecode = True
import collections
import datetime
import hashlib
import json
import math
import random
import re
import time

START = datetime.datetime.fromisoformat('2026-11-02T18:34:46+00:00')
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
OFF = [sum(L[:i]) for i in range(9)]
OPEN = [24, 24, 24, 5, 9, 5, 20, 20, 20]
TREE = [(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else
         9 if i in (4,6,7,8) and j in (4,6,7,8) else 5)
        for i in range(9) for j in range(i+1,9)]
ABC = 'abcdefghijklmnopqrstuvwxyz '

def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)

def digest(x):
    return hashlib.sha256(canon(x).encode()).hexdigest()

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def read(p):
    return json.loads(Path(p).read_text())

def write(p, x):
    Path(p).write_text(json.dumps(x, sort_keys=True, indent=2, allow_nan=False)+'\n')

def checkpoint(stage, **kw):
    now = datetime.datetime.now(datetime.timezone.utc)
    elapsed = (now-START).total_seconds()
    assert 0 <= elapsed < 10800, 'three-hour measured-awake cap'
    row = dict(stage=stage, utc=now.isoformat(), awake_seconds=elapsed,
               monotonic=time.monotonic(), **kw)
    with (R/'CLOCK.jsonl').open('a') as f:
        f.write(canon(row)+'\n')
    print(canon(row), flush=True)
    return row

def charge(stage, seconds, **kw):
    p = R/'MACHINE.jsonl'
    used = sum(json.loads(s)['seconds'] for s in p.read_text().splitlines()) if p.exists() else 0
    assert used+seconds <= 1800, 'thirty numerical machine minutes'
    row = dict(stage=stage, seconds=seconds, total_seconds=used+seconds, **kw)
    with p.open('a') as f:
        f.write(canon(row)+'\n')
    return row

def flatten(packet):
    return sum(packet, [])

def split(xs):
    return [list(xs[o:o+n]) for o,n in zip(OFF,L)]

def text_packet(pt):
    return [''.join(ABC[a] for a in body) for body in pt]

def implied_crib_positions():
    return {(b,t) for b in range(9) for t in range(8 if b<3 else 2)}

def validate_framing(pt):
    assert [len(b) for b in pt] == L
    for i,j,f in TREE:
        assert pt[i][:f] == pt[j][:f] and pt[i][f] != pt[j][f], (i,j,f)
    return dict(lengths=L, pairwise_exact_forks=len(TREE), late_isomorph_blocks_used=0)

