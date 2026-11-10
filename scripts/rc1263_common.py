"""RETCOPY: public puzzle return counts and known-key synthetic copy controls."""
import os
import sys
sys.dont_write_bytecode = True
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
           'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[_k] = '1'
import ast
import collections
import datetime as dt
import hashlib
import itertools
import json
import math
import random
import re
import shutil
import subprocess
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/rc1263'
R = ROOT/'results/retcopy_1263_20261110'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), PYTHONPYCACHEPREFIX=str(G/'cache'))
import numpy as np
from scipy import stats

START = dt.datetime.fromisoformat('2026-11-10T16:36:12+00:00')
N, A = 83, 27
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
READERS = [3*a for a in range(A)]
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
TREE = [(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
OPEN = [[0]*9 for _ in range(9)]
for i,j,n in TREE: OPEN[i][j] = OPEN[j][i] = n
REP = [[min([b]+[i for i in range(b) if t<OPEN[i][b]]) for t in range(n)] for b,n in enumerate(L)]
MASK = [np.array([r==b for r in row]) for b,row in enumerate(REP)]
BANDS = [(2,3),(4,8),(9,20),(21,40)]
SOURCES = {'en':'results/near_class_replication_20261025/generated/sources/pg1400.txt',
           'fi':'results/near_class_replication_20261025/generated/sources/pg11940.txt'}
CORPORA = {}
KINDS = ['C0nd','L1249','W4','W8','W16']

def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(name,x): write(R/(name+'.json'),x)
def pin(p):
    p = Path(p); data = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc); elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,
             free_bytes=shutil.disk_usage(ROOT).free,**kw)
    with (R/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(stage,round(elapsed,3),kw,flush=True)
    assert elapsed<9000, '2.5_HOUR_LIMIT'
    assert row['free_bytes']>=6*2**30, 'DISK_BELOW_6_GIB'
    return row
def defs(filename,names,ns):
    p=G/'frozen'/filename
    nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)

# Pure definitions only; no historical module runtime or output directory is run.
defs('rs1248_common.py',['corpus','source','metrics','inverse','eye'],globals())
_physical_ns=dict(globals())
defs('rs1248_common.py',['encode','physical'],_physical_ns)
encode_returns,physical_returns=_physical_ns['encode'],_physical_ns['physical']
defs('kc1152_models.py',['readers','banks','encode','decode'],globals())
defs('tc2_1165_models.py',['defect','endpoint','canonical_tape','legal','pulls','physical','uniform_key'],globals())
defs('wd1259_model.py',['wide_local','wide_legal','wide_key'],globals())
defs('ws1262_common.py',['key'],globals())

CONTRACT=read(G/'frozen/REBUILT_CONTRACT.json')
WINDOWS={}
for tag in ('S3','D','U'):
    c=CONTRACT['selections'][tag]
    ws=c['unproven_literal_windows']+[v['window'] for v in c['near_copy_candidates']]
    WINDOWS[tag]=sorted(ws,key=lambda w:w['id'])
assert [len(WINDOWS[t]) for t in ('S3','D','U')]==[18,25,29]
for w in WINDOWS['S3']:
    assert w in WINDOWS['U']
CELLS=[(b,t) for b,n in enumerate(L) for t in range(n)]
CELL_ID={c:i for i,c in enumerate(CELLS)}

class Union:
    def __init__(self,n): self.p=list(range(n))
    def find(self,x):
        while self.p[x]!=x:
            self.p[x]=self.p[self.p[x]];x=self.p[x]
        return x
    def union(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)

def project(pt,tag='S3'):
    """Simultaneous equality closure, lexicographically earliest source value."""
    u=Union(sum(L))
    for i,j,n in TREE:
        for t in range(n):u.union(CELL_ID[i,t],CELL_ID[j,t])
    for w in WINDOWS[tag]:
        for h in range(w['n']):u.union(CELL_ID[w['i'],w['s']+h],CELL_ID[w['j'],w['t']+h])
    flat=[pt[b][t] for b,t in CELLS]
    out=[row[:] for row in pt]
    for p,(b,t) in enumerate(CELLS):out[b][t]=flat[u.find(p)]
    assert all(out[w['i']][w['s']:w['s']+w['n']]==out[w['j']][w['t']:w['t']+w['n']] for w in WINDOWS[tag])
    return out

EVENTS={k:[(b,t) for b,n in enumerate(L) for t in range(n-k)] for k in (2,3,4)}
EVENT_ID={k:{v:i for i,v in enumerate(es)} for k,es in EVENTS.items()}
EDGES={}; ROOTS={}
for tag in ('opening','S3','U'):
    EDGES[tag]={}; ROOTS[tag]={}
    for k,es in EVENTS.items():
        edges=set()
        for i,j,n in TREE:
            for t in range(n-k):edges.add((EVENT_ID[k][i,t],EVENT_ID[k][j,t]))
        if tag!='opening':
            for w in WINDOWS[tag]:
                for h in range(w['n']-k):
                    edges.add((EVENT_ID[k][w['i'],w['s']+h],EVENT_ID[k][w['j'],w['t']+h]))
        u=Union(len(es))
        for a,b in edges:u.union(a,b)
        EDGES[tag][k]=sorted(edges)
        ROOTS[tag][k]=np.array([u.find(i) for i in range(len(es))])

def count(ct,homogeneous=False):
    out={tag:[] for tag in ('raw','opening','S3','U')}
    for k,es in EVENTS.items():
        active=np.array([ct[b][t]==ct[b][t+k] for b,t in es])
        out['raw'].append(int(active.sum()))
        for tag in ('opening','S3','U'):
            edges=EDGES[tag][k]
            if homogeneous:
                # Only the planted S3 layout is guaranteed homogeneous for S3.
                # U is descriptive and always uses the active-event graph.
                if tag in ('opening','S3'):
                    assert all(active[a]==active[b] for a,b in edges)
            u=Union(len(es))
            for a,b in edges:
                if active[a] and active[b]:u.union(a,b)
            out[tag].append(len({u.find(i) for i in np.flatnonzero(active)}))
    return out

def independent(ct):
    """Occurrence-pair enumeration plus graph flood fill, without union-find."""
    out={tag:[] for tag in ('raw','opening','S3','U')}
    for k in (2,3,4):
        actual=set()
        for b,row in enumerate(ct):
            pp=collections.defaultdict(list)
            for t,y in enumerate(row):pp[y].append(t)
            for positions in pp.values():
                for a,z in itertools.combinations(positions,2):
                    if z-a==k:actual.add((b,a))
        out['raw'].append(len(actual))
        for tag in ('opening','S3','U'):
            adjacency={e:set() for e in actual}
            maps=[dict(i=i,j=j,s=0,t=0,n=n) for i,j,n in TREE]
            if tag!='opening':maps+=WINDOWS[tag]
            for w in maps:
                for h in range(w['n']-k):
                    a=(w['i'],w['s']+h);b=(w['j'],w['t']+h)
                    if a in actual and b in actual:
                        adjacency[a].add(b);adjacency[b].add(a)
            seen=set();components=0
            for v in actual:
                if v in seen:continue
                components+=1;stack=[v];seen.add(v)
                while stack:
                    v=stack.pop()
                    for z in adjacency[v]-seen:seen.add(z);stack.append(z)
            out[tag].append(components)
    return out

def independent_historical(ct):
    """All40 historical gaps/bands via glyph occurrence pairs, no lag slices."""
    gaps=[0]*40
    for b,row in enumerate(ct):
        positions=collections.defaultdict(list)
        for t,y in enumerate(row):positions[y].append(t)
        for pp in positions.values():
            for t,j in itertools.combinations(pp,2):
                if j-t<=40 and REP[b][j]==b:gaps[j-t-1]+=1
    out={f'G{k}':v for k,v in enumerate(gaps,1)}
    for lo,hi in BANDS:out[f'B{lo}_{hi}']=sum(gaps[lo-1:hi])
    return out

def packet(kind,lang,index,phase,copies=True):
    phase_id={'check':0,'pilot':1,'main':2,'replay':3}[phase]
    seed=1263000000000+phase_id*1000000000+100000000*(lang=='fi')+index
    pt,offsets=source(lang,seed)
    if copies:pt=project(pt)
    q,U,meta=key(kind,seed+10000000*(KINDS.index(kind)+1))
    ct=encode(pt,U,q)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    return count(ct,homogeneous=copies),dict(seed=seed,offsets=offsets,**meta),pt,q,U,ct

def range95(x):
    return [int(v) for v in np.quantile(x,[.025,.975],method='inverted_cdf')]
def placement(x,y):
    lo=(1+sum(v<=y for v in x))/(len(x)+1)
    hi=(1+sum(v>=y for v in x))/(len(x)+1)
    p=min(1.,2*min(lo,hi))
    return dict(observed=y,central95=range95(x),mean=float(np.mean(x)),
                p_two_sided=p,p_bonferroni30=min(1.,30*p),lower_tail=lo,upper_tail=hi)
