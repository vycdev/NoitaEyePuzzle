"""Follow-up 5. Separate the planted ties from the scored interval catalogue."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
import os
from pathlib import Path
import struct
import subprocess
import time

from audit import check_text,independent
from estimate import POLICIES,evaluate
from generate import label
from model import CELLS, TMP, OUT, L, save, scores, stream, plan, build
from precision import inputs,run
from test import MENUS

NREF,NOWN=300000,1000
SHORT=struct.Struct('<BHIHBBBBBIII')
KEEP=[0,1,2,3,4,5,6,7,8,13,16,17]
KEPT=sum(1<<j for j in KEEP)
ATLAS12=[L.ATLAS[j] for j in KEEP]


def setup():
    env=dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    subprocess.run(['clang++','-std=c++17','-DRELAX','-O3',Path(__file__).with_name('fast.cpp'),
                    '-o',TMP/'short'],env=env,check=True)
    full=L.ATLAS
    plan.cache_clear()
    try:
        # Prepare all 144 alternatives with the shorter list of ties.
        L.ATLAS=ATLAS12
        for m,l in product(POLICIES,('EN','FI')):
            for k in product(range(1,5),range(1,5),[4] if m=='five' else range(1,5)):
                plan(m,k)
        assert plan.cache_info().currsize==144
    finally:
        L.ATLAS=full
    # Export whole windows for scoring. plan() uses the cached 12-link roots.
    for m,l in product(POLICIES,('EN','FI')):
        inputs(m,l,True)
    assert plan.cache_info().misses==144


def g8(m,l):
    rng=stream('shortG8',m,l)
    rows=[]
    for i in range(500):
        tx,k,_,_=build(rng,l,m)
        ct,_=L.encode_packet('G8',rng,tx,l)
        v=scores(ct)
        if i<100:
            check_text(tx,m,k,ATLAS12)
            assert v==independent(ct)
        rows.append(v)
    return rows


def summary(c,g,ctrl):
    m,l,a=c
    raw=(TMP/('short_'+label(c)+'.dat')).read_bytes()
    hist=[Counter() for _ in range(7)]
    masks=Counter()
    for rec in SHORT.iter_unpack(memoryview(raw)[:NREF*SHORT.size]):
        for h,x in zip(hist,rec):
            h[x]+=1
        masks[rec[-1]]+=1
    assert all((mask&KEPT)==KEPT for mask in masks)
    iso=Counter()
    for mask,n in masks.items():
        iso[bin(mask).count('1')]+=n
    own=[r[:7] for r in SHORT.iter_unpack(memoryview(raw)[NREF*SHORT.size:])]
    others=dict(own=own,G8=ctrl['G8']['P_'+l],matched=g[m,l],N3=ctrl['N3'])
    assert len(own)==NOWN
    out=evaluate(hist,others,MENUS,scores(L.EYES))
    out.update(iso=iso,strict=hist[4],individual_iso=[sum(n for v,n in masks.items() if v>>j&1) for j in range(18)])
    for name in MENUS:
        z=out[name]['reject_n']
        out[name]['powered']=z['own'][0]<=20 and z['G8'][0]>=400
    print(label(c),iso[18],hist[4][18],out['seven'],out['six']['p'],flush=True)
    return out


if __name__=='__main__':
    start=time.monotonic()
    setup()
    with ThreadPoolExecutor(max_workers=2) as pool:
        samples=dict(pool.map(run,[(c,NREF+NOWN,'short',ATLAS12) for c in CELLS]))
    ctrl=json.loads((OUT/'controls.json').read_text())
    g={(m,l):g8(m,l) for m,l in product(POLICIES,['EN','FI'])}
    assert plan.cache_info().misses==144
    stats={label(c):summary(c,g,ctrl) for c in CELLS}
    save('reduced',dict(keep=[r[0] for r in ATLAS12],samples=samples,cells=stats,
                        elapsed=round(time.monotonic()-start,3)))
