"""LAWPLACE: fixed-law Noita puzzle plants; one numerical worker."""
import os
import sys
sys.dont_write_bytecode = True
THREAD_VARS = ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
    'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS',
    'RAYON_NUM_THREADS','UV_THREADPOOL_SIZE')
for name in THREAD_VARS:
    os.environ[name] = '1'
import ast
import collections
import datetime as dt
import functools
import hashlib
import json
import random
import re
import shutil
import time
import unicodedata
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/lp1329'
R = ROOT/'results/lawplace_1329_20261116'
START = dt.datetime.fromisoformat('2026-11-16T17:00:31+00:00')
LIMIT = 7200
N, A = 83, 27
L = [98,102,117,101,136,123,118,119,113]
NODES = [(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),
    (9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
LAWS = ('L1249','W4','W8','GEN-N','GEN-W4','C0nd')
LANGS = ('en','fi')
STATS = ('F','G2','G3','R')
for path in (G/'tmp',G/'cache',G/'packets',G/'metrics',R):
    path.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),
    XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')

def defs(path,names,ns):
    nodes = [n for n in ast.parse(Path(path).read_text()).body
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)

# Load pure predecessor definitions, without executing their filesystem setup.
defs(ROOT/'scripts/sg1328_common.py',
    {'read','write','utc','pin','inverse','layout','keyspace','encode',
     'physical','roundtrip','corpora','geometry'},globals())
defs(ROOT/'scripts/eg1279_priors.py',{'opening','lcp'},globals())
PAIRS = [(i,j,opening(i,j)) for i in range(9) for j in range(i+1,9)]
defs(ROOT/'scripts/eg1279_common.py',{'Union','partition'},globals())
defs(ROOT/'scripts/eg1279_generator.py',{'tree_source','source'},globals())
_ip = dict(lcp=lcp,GAPS=list(range(4,41,3)))
defs(ROOT/'scripts/ip1319_power.py',{'statistic'},_ip)
forbidden_statistic = _ip['statistic']

def dump(name,obj):
    write(R/(name+'.json'),obj)

def clock(stage,**details):
    now = dt.datetime.now(dt.timezone.utc)
    elapsed = (now-START).total_seconds()
    row = dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,
        free_bytes=shutil.disk_usage(ROOT).free,**details)
    with (R/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    assert elapsed < LIMIT, 'TWO_HOUR_AWAKE_LIMIT'
    assert row['free_bytes'] >= 6*1024**3, 'DISK_BELOW_6_GIB'
    return row

def seed_for(phase,lang,law,index):
    return 1329000000000+phase*10**9+LANGS.index(lang)*10**8+LAWS.index(law)*10**6+index

def plant(lang,law,seed,index,phase):
    """1328 samplers with fixed 3j, or its generic bank and selected move law."""
    book,body = corpora(phase)[lang][index%2]
    pt,provenance = source(body,seed,'T')
    rng = random.Random(seed+17*10**12)
    tries = 1
    if law.startswith('GEN-'):
        # Unchanged1328 convention: legal pinned identity row0, +1 advance.
        while True:
            rs = rng.sample(range(N),A)
            if (rs[0]-1)%N not in rs:
                break
            tries += 1
        actual = 'L1249' if law=='GEN-N' else 'W4'
        spacing,orientation = None,None
    else:
        rs,orientation = layout(3)
        actual = law
        spacing = 3
    ns = keyspace(rs)
    key_seed = seed+19*10**12
    q,U,meta = ns['key'](actual,key_seed)
    T = [[(x-1)%N for x in row] for row in U]
    if actual=='L1249':
        assert ns['legal'](T)
        assert sum(t==list(range(N)) for t in T)==1, 'EXTRA_IDENTITY_DRAW'
    if actual.startswith('W'):
        assert ns['wide_legal'](T,N,A,int(actual[1:]))
    assert all(sorted(u)==list(range(N)) for u in U)
    assert all(U[a][r]!=rs[a] for a in range(A) for r in rs)
    ct = encode(pt,q,U,rs)
    assert list(map(len,ct))==L
    assert all(lcp(ct[i],ct[j])==d for i,j,d in PAIRS)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    assert roundtrip(ct,q,U,rs)==pt
    return dict(ciphertext=ct,plaintext=pt,q=q,U=U,readers=rs,
        language=lang,law=law,seed=seed,key_seed=key_seed,book=book,
        spacing=spacing,orientation=orientation,reader_attempts=tries,
        key_metadata=meta,source=provenance)

def statistic(ct):
    """F calls the unchanged1319 counter; other returns use identical cuts."""
    old = forbidden_statistic(ct)
    cuts = old['cuts']
    counts = []
    opportunities = []
    for gap in range(2,41):
        count = opp = 0
        for j,row in enumerate(ct):
            start = max(0,cuts[j]-gap)
            stop = len(row)-gap
            ar = np.asarray(row,dtype=np.int64)
            count += int(np.count_nonzero(ar[start:stop]==ar[start+gap:stop+gap]))
            opp += stop-start
        counts.append(count)
        opportunities.append(opp)
    assert old['forbidden_returns']==sum(counts[g-2] for g in range(4,41,3))
    return dict(F=old['forbidden_returns'],G2=counts[0],G3=counts[1],
        R=sum(counts),cuts=cuts,counts=counts,opportunities=opportunities)

def independent(ct):
    seen = set()
    counts = [0]*39
    opp = [0]*39
    for row in ct:
        for end in range(2,len(row)):
            history = tuple(row[:end+1])
            for gap in range(2,min(40,end)+1):
                event = (gap,history)
                if event in seen:
                    continue
                seen.add(event)
                opp[gap-2] += 1
                counts[gap-2] += int(row[end-gap]==row[end])
    return dict(F=sum(counts[g-2] for g in range(4,41,3)),
        G2=counts[0],G3=counts[1],R=sum(counts),counts=counts,opportunities=opp)

def source_check():
    ns = globals().copy()
    defs(ROOT/'scripts/sg1328_run.py',{'source_check'},ns)
    return ns['source_check']()

def accept(v,intervals,law):
    by_language = {lang:all(intervals[law][lang][s][0]<=v[s]<=intervals[law][lang][s][1]
        for s in STATS) for lang in LANGS}
    return dict(compatible=any(by_language.values()),by_language=by_language)

PIN_PATHS = [
    'scripts/lp1329_common.py','scripts/lp1329_run.py',
    'scripts/sg1328_common.py','scripts/sg1328_run.py','scripts/ip1319_power.py',
    'scripts/eg1279_priors.py','scripts/eg1279_common.py','scripts/eg1279_generator.py',
    'results/eyegeom_1279_20261110/EYE_GEOMETRY.json',
    'results/retwidth_1264_20261110/SOURCES1264.json',
    'results/eyegeom_1279_20261110/SOURCES.json']

def verify():
    seal = read(R/'PROTOCOL_SEAL.json')
    assert pin(R/'PROTOCOL.json')==seal['protocol']
    protocol = read(R/'PROTOCOL.json')
    assert [pin(ROOT/p['path']) for p in protocol['code_and_input_pins']]==protocol['code_and_input_pins']
    assert pin(R/'CALIBRATION.json')==protocol['calibration']
    return protocol
