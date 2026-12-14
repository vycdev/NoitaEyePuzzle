"""Follow-up 10. Detector-conditioned geometry with independent Python replay."""
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
import io
import json
import os
import struct
import subprocess
import time

from audit import unpack
from conditional import REC
from model import TMP,OUT,L,save
from moving import intervals,OFFSETS
from test import tails

EXE=TMP/'geometry'


def direct(rows):
    total=repeat=conflict=0
    sizes=[]
    common=None
    for p,q,d in OFFSETS:
        groups=[]
        for a,b in intervals(rows,p,q,d):
            if not groups or groups[-1][-1][1]<=a:
                groups.append([])
            groups[-1].append((a,b))
        selected=max(groups,key=len)
        sizes.append(len(selected))
        x,y=rows[p],rows[q]
        indices=set()
        rep=set()
        for a,b in selected:
            indices.update(range(a,b))
            last={}
            for t in range(a,b):
                if x[t] in last:
                    rep.add((last[x[t]],t))
                last[x[t]]=t
        total+=len(indices)
        repeat+=len(rep)
        conflict+=sum((x[i]==x[j])!=(y[i+d]==y[j+d]) for i,j in combinations(indices,2))
        aligned={i-(3 if p==7 else 0) for i in indices}
        common=aligned if common is None else common & aligned
    return total,len(common),repeat,conflict,*sorted(sizes),L.s2(rows)


def play(item):
    key,meta=item
    tag,l,a=key.split('_')
    t=time.monotonic()
    out=io.BytesIO(subprocess.check_output([EXE,TMP/('moving_three_five_'+l),TMP/l,str(meta['seed']),
                                a,str(meta['proposed']),str(int(tag=='condition'))]))
    assert len(out.getvalue())==meta['hits']['balanced']*32+min(20,meta['hits']['balanced'])*1027
    baseline=(TMP/meta['file']).read_bytes()
    rows=[]
    for rec in REC.iter_unpack(baseline):
        if not rec[14]:
            continue
        row=struct.unpack('<8i',out.read(32))
        if len(rows)<20:
            assert direct(unpack(out))==row
        assert row[7]==rec[1] and sum(row[4:7])-3==rec[13]
        rows.append(row)
    assert len(rows)==meta['hits']['balanced']
    print(key,len(rows),round(time.monotonic()-t,3),flush=True)
    return key,rows


def summary(rows,eye,unfiltered):
    n=len(rows)
    if n==0:
        return dict(n=0)
    split=n*4//5 if unfiltered else n
    cols=[sorted(col) for col in zip(*rows[:split])]
    info=dict(n=n,ntrain=split,S2le=sum(r[7]<=53 for r in rows),
              bands=[[col[int((split-1)*q)] for q in (.025,.5,.975)] for col in cols])
    if unfiltered:
        def score(v):
            counts=tails(cols[:4],v[:4])
            return min(1,8*(1+min(map(min,counts)))/(split+1))
        info.update(tails=tails(cols[:4],eye[:4]),p=score(eye),
                    rejected=sum(score(v)<=.01 for v in rows[split:]))
    return info


if __name__=='__main__':
    begin=time.monotonic()
    env=dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    subprocess.run(['clang++','-std=c++17','-O3',Path(__file__).with_name('geometry.cpp'),'-o',EXE],
                   env=env,check=True)
    runs=json.loads((OUT/'conditional.json').read_text())['cells']
    with ThreadPoolExecutor(max_workers=2) as pool:
        replay=dict(pool.map(play,runs.items()))
    eye=direct(L.EYES)
    result={}
    for k,rows in replay.items():
        subset=[r for r in rows if r[4:7]==(2,3,4)]
        result[k]=dict(balanced=summary(rows,eye,k.startswith('free')),
                       exact=summary(subset,eye,k.startswith('free')))
    save('geometry',dict(eye=eye,cells=result,seconds=round(time.monotonic()-begin,3)))
    print('eye',eye)
