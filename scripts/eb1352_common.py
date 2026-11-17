"""EYEBUDGET: finite synthetic deck-puzzle counts; no Eye glyph reader."""
import os
import sys

sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[name] = '1'

import csv
import datetime as dt
import hashlib
import itertools
import json
import math
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/eb1352'
R = ROOT / 'results/eyebudget_1352_20261117'
if os.environ.get('EB1352_REPLAY_ROOT'):
    replay_root = Path(os.environ['EB1352_REPLAY_ROOT']).resolve()
    assert replay_root.is_relative_to(G) and replay_root != G
    G = replay_root / 'bulk'
    R = replay_root / 'receipts'
SCOPE = json.loads((R / 'SCOPE.json').read_text())
for name in ('TMPDIR', 'TMP', 'TEMP'):
    os.environ[name] = str(G / 'tmp')
os.environ['XDG_CACHE_HOME'] = str(G / 'cache')
os.environ['CLANG_MODULE_CACHE_PATH'] = str(G / 'cache/clang')
LAWS = ('L1249', 'W4', 'W8', 'free')


def dump(name, value):
    (R / (name + '.json')).write_text(json.dumps(value, indent=2, sort_keys=True,
                                               allow_nan=False) + '\n')


def clock(stage, **extra):
    elapsed = time.monotonic() - SCOPE['start_monotonic']
    row = dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(), stage=stage,
               awake_seconds=elapsed, **extra)
    with (R / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row) + '\n')
    print(json.dumps(row), flush=True)
    assert elapsed < 9000, 'EYEBUDGET_AWAKE_CAP'
    return elapsed


def pin(path):
    p = Path(path)
    b = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b),
                sha256=hashlib.sha256(b).hexdigest())


def csvwrite(name, rows):
    with (R / (name + '.csv')).open('w') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def derange(n):
    if n == 0:
        return 1
    if n == 1:
        return 0
    a, b = 1, 0
    for k in range(2, n + 1):
        a, b = b, (k - 1) * (a + b)
    return b


def choose(n, k):
    return math.comb(n, k) if n >= k else 0


def rowcount(n, law):
    if law == 'L1249':
        return 1 + 2 * choose(n, 3) + 3 * choose(n, 4)
    if law == 'free':
        return math.factorial(n)
    return sum(choose(n, k) * derange(k)
               for k in range(min(n, int(law[1:])) + 1))


def accepted(n, law, bank, j):
    """Exact forbidden-preimage count; events are mutually exclusive."""
    total = rowcount(n, law)
    fixed = rowcount(n - 1, law)
    edge, rem = divmod(total - fixed, n - 1)
    assert rem == 0
    b = (bank[j] - 1) % n
    has_fixed_edge = int(b in bank)
    return total - has_fixed_edge * fixed - (len(bank) - has_fixed_edge) * edge


def support(p):
    return sum(i != v for i, v in enumerate(p))


def is_l1249(p):
    seen = set()
    cycles = 0
    for i in range(len(p)):
        if i not in seen:
            cycles += 1
            while i not in seen:
                seen.add(i)
                i = p[i]
    return len(p) - cycles in (0, 2)


def rowlegal(p, bank, j):
    n = len(p)
    return all((p[r] + 1) % n != bank[j] for r in bank)


def geometry():
    # This committed file has other branches. Only these named S3/count fields
    # are used; no glyphs, historical answers or other source branches enter.
    p = ROOT / 'results/eyegeom_1279_20261110/EYE_GEOMETRY.json'
    x = json.loads(p.read_text())
    return {k: x[k] for k in ('lengths', 'opening_pairs', 'opening_tree', 'S3')}
