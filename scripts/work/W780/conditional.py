"""Follow-up 9. Stop by proposal count, never by number of successes."""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import io
import os
from pathlib import Path
import struct
import subprocess
import time

from model import TMP,L,receipt,save,stream
from moving import verify_links,selection,intervals,OFFSETS,ATLAS12
from precision import verify
from generate import label

CELLS=[(l,a) for a in [100,75,50] for l in ['EN','FI']]
REC=struct.Struct('<BHIHBBBBBIIIHHBB')
BIN=TMP/'conditional'
BREAKS=selection()['three'][0]


def verify_overlap(rows,rec):
    counts=[]
    for p,q,d in OFFSETS:
        groups=[]
        for a,b in intervals(rows,p,q,d):
            if groups and groups[-1][1]>a:
                groups[-1]=(groups[-1][0]+1,b)
            else:
                groups.append((1,b))
        counts.append(max([1]+[z[0] for z in groups]))
    assert sum(counts)-3==rec[13]
    assert all(v>=t for v,t in zip(sorted(counts),[2,3,4]))==bool(rec[14])
    if rec[4]==18:
        conflicts=0
        for i,(_,p,a,q,b,w) in enumerate(L.ATLAS):
            for _,u,x,v,y,n in L.ATLAS[:i]:
                if p!=u or q!=v or b-a!=y-x or min(a+w,x+n)<=max(a,x):
                    continue
                start=min(a,x)
                end=max(a+w,x+n)
                conflicts+=not L.iso(rows[p][start:end],rows[q][start+b-a:end+b-a])
        assert (conflicts==10)==rec[15]


def run(task):
    (l,a),tag,n=task
    name=label([tag,l,a])
    seed=stream(tag,l,a).getrandbits(64)
    dest=TMP/(name+'.dat')
    path=TMP/('moving_three_five_'+l)
    start=time.monotonic()
    filtered=tag!='free'
    pipe=io.BytesIO(subprocess.check_output([BIN,path,TMP/l,str(seed),str(a),str(n),dest,str(int(filtered))]))
    seconds=time.monotonic()-start
    size=dest.stat().st_size
    keep=size//REC.size
    assert size%REC.size==0 and (filtered or keep==n)
    def additional(tx,k,rows,rec):
        verify_links(tx,BREAKS)
        verify_overlap(rows,rec)
    verify(pipe,'five',l,REC,ATLAS12,additional,min(keep,100))
    panel,packet,redraw=map(int,pipe.read().split())
    print(name,n,keep,round(seconds,3),flush=True)
    return name,dict(proposed=n,accepted=keep,verified=min(keep,100),panel=panel,packet=packet,illegal=redraw,
                     seconds=round(seconds,5),file=dest.name,seed=seed,**receipt(dest))


def stats(r):
    hists={z:Counter() for z in ['S2','S3','S4x9','strict','H']}
    hits=Counter()
    for rec in REC.iter_unpack((TMP/r['file']).read_bytes()):
        for h,x in zip(hists.values(),[*rec[1:5],rec[13]]):
            h[x]+=1
        hits['balanced']+=rec[14]
        hits['strict_and_distinct']+=rec[15]
        hits['strict']+=rec[4]==18
        hits['H_ge6']+=rec[13]>=6
        hits['S2_and_H']+=rec[1]<=53 and rec[13]>=6
        hits['S2_and_strict']+=rec[1]<=53 and rec[4]==18
    n=r['accepted']
    def quant(h,q):
        s=0
        for k,v in sorted(h.items()):
            s+=v
            if s>=n*q:
                return k
    bands={k:[quant(v,q) for q in [.025,.5,.975]] for k,v in hists.items()}
    lo=sum(y for x,y in hists['S2'].items() if x<=53)
    hi=sum(y for x,y in hists['S2'].items() if x>=53)
    return dict(bands=bands,S2le=lo,S2ge=hi,S2p=min(1,2*(1+min(lo,hi))/(n+1)) if n else None,hits=hits)


if __name__=='__main__':
    begin=time.monotonic()
    env=dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    subprocess.run(['clang++','-std=c++17','-DRELAX','-DOVERLAP','-DCONDITION','-O3',
                    Path(__file__).with_name('fast.cpp'),'-o',BIN],env=env,check=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        pilots=dict(pool.map(run,[(c,'filterbench',100000) for c in [('EN',50),('FI',100)]]))
        sec=max(r['seconds'] for r in pilots.values())
        div=next(d for d in [1,2,4,8,16] if 520*sec/d<=960 or d==16)
        # Exact regeneration on hosts with different timing.
        if os.environ.get('W780_REPLAY')=='1':
            div=1
        print('budget divisor',div,'projection',520*sec/div,flush=True)
        a=dict(pool.map(run,[(c,'free',500000) for c in CELLS]))
        b=dict(pool.map(run,[(c,'condition',{50:2000000,75:10000000,100:40000000}[c[1]]//div) for c in CELLS]))
    out={k:dict(**r,**stats(r)) for k,r in {**a,**b}.items()}
    save('conditional',dict(pilots=pilots,divisor=div,cells=out,seconds=round(time.monotonic()-begin,3)))
