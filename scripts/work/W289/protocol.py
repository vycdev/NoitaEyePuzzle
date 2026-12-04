"""Shared public settings and artifact I/O for the W289 experiment."""

from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / 'generated/work_W289'
RESULTS = ROOT / 'results/work/W289'
W130 = ROOT / 'scripts/work/W130'
sys.path.insert(0, str(W130))
P = 83
DOSES = (1, 2, 4)
CPU_CAP = 60


def stencil(p, curves, points):
    return tuple((t, s * pow(t, -1, p) % p) for s in curves for t in points)


FIT = stencil(P, range(1, 5), range(1, 10))
HELD = stencil(P, range(1, 5), range(10, 13))


@lru_cache(maxsize=None)
def charts(p):
    return ((), *combinations(range(p), 2))


def relabel(word, swap):
    if not swap:
        return tuple(word)
    a, b = swap
    return tuple(b if z == a else a if z == b else z for z in word)


def projections(word, p):
    groups = {}
    for index, swap in enumerate(charts(p)):
        groups.setdefault(relabel(word, swap), []).append(index)
    return groups


def positions(table, cells):
    return tuple(table[x][y] for x, y in cells)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(value, ensure_ascii=True, separators=(',', ':'), sort_keys=True).encode() + b'\n'
    path.write_bytes(data)
    return sha256(data).hexdigest()


def read_json(path, digest=None):
    data = path.read_bytes()
    if digest is not None and sha256(data).hexdigest() != digest:
        raise ValueError(f'SHA-256 mismatch for {path.name}')
    return json.loads(data)


def pin(path):
    data = path.read_bytes()
    return {'path': str(path.relative_to(ROOT)), 'bytes': len(data), 'sha256': sha256(data).hexdigest()}
