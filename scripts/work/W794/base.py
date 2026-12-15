"""Checked inputs and the W780 five schedule without shifted ties. No earlier jobs run."""
import ast
import csv
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import sys
from functools import lru_cache
from operator import itemgetter
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
ROOT = HERE.parents[2]
TMP = ROOT / 'generated/work_W794'
OUT = ROOT / 'results/work/W794'
TMP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
INPUT = {
    'deck.json': ROOT / 'results/work/W671/deck.json',
    'messages.json': ROOT / 'data/derived/messages.json',
    'trigrams.csv': ROOT / 'data/derived/trigrams.csv',
    'kal_en.txt': ROOT / 'data/reference_texts/kalevala_english_pg5186.txt',
    'kal_fi.txt': ROOT / 'data/reference_texts/kalevala_finnish_pg7000.txt',
    'ATLAS.json': ROOT / 'results/eye_passage_context_atlas_20261029/ATLAS.json',
}
for key, path in INPUT.items():
    link = TMP / key
    if not link.is_symlink():
        link.symlink_to(path)
    assert link.resolve() == path
# W758F creates its own output directory at import. Run its unchanged code here.
f = TMP / 'w758flib.py'
lib = WORK / 'W758F/w758flib.py'
if not f.exists():
    f.write_bytes(lib.read_bytes())
assert f.read_bytes() == lib.read_bytes()
os.environ.update(W773_SRC=str(TMP), W765_DATA=str(TMP))
for w in (679, 721, 765, 766, 767, 772, 773):
    sys.path.insert(0, str(WORK / f'W{w}'))
import w773lib as L
import w772lib as X
import w721lib as W
sys.path.insert(0,str(HERE))

E = L.EYES
DK = X.DK
D = DK['D']
LEN = X.LENS
NCLK = X.CMAX
SPEC = {f'{d}.{r}': (d, 'c1' if r == 'SD' else 'F3'+r, 1)
        for d in ('D','D9') for r in ('SD','U0','U1')}
READ = list(SPEC)
I, J = X.OP*NCLK+X.OC, X.OQ*NCLK+X.OC
NEXT = np.flatnonzero((np.diff(I) == 1) & (np.diff(J) == 1))
assert E == X.EYES and L.LENS == LEN and DK == W.decks()
LANG = ('EN', 'FI')
DEPTH = (2, 3, 4)
CELLS = list(itertools.product(LANG, DEPTH))
A = {l: len(L.TEXT[l][1]) for l in LANG}
for lang in LANG:
    assert L.TEXT[lang][0] == X.L.book(lang+str(A[lang]))
EDITS = [(0,1,25,4), (0,1,33,4), (6,8,21,4), (6,8,28,1),
         (6,8,32,3), (6,8,36,2), (6,8,41,1)]
RUNS = [(0,1,29,32), (0,1,37,49), (6,8,25,27), (6,8,29,31),
        (6,8,35,35), (6,8,38,40), (6,8,42,42)]
CP, CQ, CC = np.array([(p,q,c) for p,q,i,j in RUNS for c in range(i,j+1)]).T
EP, EQ, EC = np.array([(p,q,i+k-1) for p,q,i,k in EDITS]).T
OTHER = set(X.OTHER)
assert len(CC) == 28 and len(NEXT) == sum((p,q,c+1) in OTHER for p,q,c in X.OTHER)


def selected(file, names, env):
    """Reuse exact definitions without running top-level setup from other jobs."""
    path = WORK / file
    tree = ast.parse(path.read_text())
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name in names]
    assert len(tree.body) == len(names)
    exec(compile(tree, str(path), 'exec'), env)
    return env


nc_key = selected("W773/posthoc.py",["nc_key"],dict(itemgetter=itemgetter))["nc_key"]
model = selected('W780/model.py', ('header','edits','plan','build','encode'),
                 dict(L=L, W=L.W7, D=D, lru_cache=lru_cache, INPUT=INPUT,
                      csv=csv, itertools=itertools, json=json))
header = model['header']()
# The only change to W780.plan is dropping its shifted unions (W773 N).
# Cache this one plan while the atlas is empty. The header was checked above.
model['L'] = SimpleNamespace(**{**vars(L), 'ATLAS': []})
ids, changes, req, endpoints = model['plan']('five',(4,4,4))
for p,row in enumerate(ids):
    for c,r in enumerate(row):
        assert r % 1000 == c
        for q in range(p):
            tie = c > 0 and c <= L.SPRE[q,p] or any(
                (q,p) == (a,b) and i <= c <= j for a,b,i,j in RUNS)
            assert (c < LEN[q] and ids[q][c] == r) == tie
assert set((q,c) for q,c,_ in endpoints) == {(q,t) for p,q,c,k in EDITS for t in (c,c+k-1)}
C = selected('W778/common.py',
             ('hist','simple_input','grid','equal','count','reader','loops','ref_trace'),
             dict(np=np, X=X, L=X.L, DK=DK, W=W, I=I, J=J, NEXT=NEXT, LEN=LEN, NCLK=NCLK))
physical = selected('W778/own_plants.py', ['physically_encode'],
                    dict(SPEC=SPEC, DK=DK, W=W, E=E, LEN=LEN))['physically_encode']


def rng(*parts):
    return random.Random('/'.join(map(str, (794,) + parts)))


def gen(*parts):
    return np.random.default_rng(rng(*parts).getrandbits(128))


def dump(name, obj):
    (OUT / (name+'.json')).write_text(json.dumps(obj, ensure_ascii=False, allow_nan=False,
        separators=(',',':'), default=lambda v: v.tolist())+'\n')


def receipt(path):
    data = path.read_bytes()
    return [len(data), hashlib.sha256(data).hexdigest()]


class FixedLengths:
    """W780.build samples exactly two lengths via randint, all text via randrange."""
    def __init__(self, g):
        self.randrange = g.randrange

    def randint(self, a, b):
        assert (a,b) == (1,4)
        return 4


def packet(g, lang, stats):
    tx,k,f,attempt = model['build'](FixedLengths(g), lang, 'five')
    assert k == (4,4,4)
    stats[0] += f
    stats[1] += attempt
    return tx


def validate(x):
    for (p,q),s in L.SPRE.items():
        assert (x[:,p,1:s+1] == x[:,q,1:s+1]).all()
        assert (x[:,p,s+1] != x[:,q,s+1]).all()
    assert (x[:,CP,CC] == x[:,CQ,CC]).all()
    assert (x[:,0,50] != x[:,1,50]).all()
    for p,q,c,k in EDITS:
        for i in (c,c+k-1):
            assert (x[:,p,i] != x[:,q,i]).all()


def texts(g, lang, n, stats):
    x = np.full((n,9,NCLK), -1, np.int16)
    for i in range(n):
        for j,t in enumerate(packet(g,lang,stats)):
            x[i,j,1:LEN[j]] = t
    validate(x)
    return x


def ranks(g,x,h):
    """Realize the queried part of each injection, in panel order."""
    y = g.integers(82,size=x.shape,dtype=np.int16)
    for j in range(1,9):
        same = h[:,:j] == h[:,j:j+1]
        duplicate = same & (x[:,:j] == x[:,j:j+1])
        for k in range(j):
            np.copyto(y[:,j],y[:,k],where=duplicate[:,k])
        distinct = same & ~duplicate
        bad = ((y[:,:j] == y[:,j:j+1]) & distinct).any(axis=1)
        i,c = np.where(bad)
        while len(i):
            y[i,j,c] = g.integers(82,size=len(i),dtype=np.int16)
            bad = ((y[i,:j,c] == y[i,j,c,None]) & distinct[i,:,c]).any(axis=1)
            i,c = i[bad],c[bad]
    y[x < 0] = -1
    return y


def count(y):
    mismatches = y[:,CP,CC] != y[:,CQ,CC]
    k,r = C['count'](C['equal'](y)).T
    return np.column_stack((mismatches.sum(1),r,k)).astype(np.int16)


def slow(y, detail=False):
    a = y.tolist()
    (k,r),pairs = C['loops'](a,True)
    wrong = []
    for p,q,c,w in EDITS:
        after = [z for u,v,z,n in EDITS if (p,q)==(u,v) and z>c]
        end = min(after) if after else (50 if p==0 else 43)
        wrong.append([t for t in range(c+w,end) if a[p][t] != a[q][t]])
    vals = [sum(map(len,wrong)),r,k]
    return (vals,wrong,pairs) if detail else vals


def audit_ranks(x,h,b,y,m):
    """Recreate partial tables with direct substring keys and invert every event."""
    key = f'Hb{m}'
    for tx,hx,bx,yy in zip(x,h,b,y):
        inp = C['simple_input'](tx,bx,key,1)
        forward,reverse = {},{}
        for j,n in enumerate(LEN):
            for c in range(1,n):
                u,past = inp[j][c]
                assert hx[j,c] == int('1'+''.join(map(str,past)),2)
                v = int(yy[j,c])
                assert 0 <= v < 82
                assert forward.setdefault((c,past,u),v) == v
                assert reverse.setdefault((c,past,v),u) == u
        assert slow(yy) == count(yy[None])[0].tolist()


def roundtrip(y, extra=0):
    for name,spec in SPEC.items():
        packs = physical(name,y)
        trace, good = C['reader'](C['grid'](packs),spec)
        assert good.all() and np.array_equal(trace,y)
        for i in range(min(extra,len(y))):
            assert np.array_equal(C['ref_trace'](packs[i],spec),y[i])


if __name__ == '__main__':
    paths = list(INPUT.values()) + [WORK / path for path in (
        'W679/w679.py','W721/w721lib.py','W758F/w758flib.py','W765/w765lib.py',
        'W766/w766lib.py','W767/w767lib.py','W772/w772lib.py','W773/w773lib.py',
        'W773/posthoc.py','W778/common.py','W778/own_plants.py','W778/forks.py','W780/model.py')]
    dump('inputs',dict(header=header, readers=SPEC, other=len(I), adjacent=len(NEXT),
                       edits=EDITS, runs=RUNS, python=sys.version, numpy=np.__version__,
                       files={str(f.relative_to(ROOT)):receipt(f) for f in paths}))
    print(READ,header,len(I),len(NEXT))
