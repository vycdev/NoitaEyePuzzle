"""Follow-up 6. Remove prior knowledge of all change locations."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from ctypes import c_int,create_string_buffer
import os
import subprocess
import time
from base import L,EYE,CELLS,START,WIDTH,TMP,model,stream,change,alignment,save
from setup import HERE
from short import make,variant
from flexible import evaluate,lib
from placement import PAIRS,bounds,menu

EXE=TMP/'all'
ARMS=('short','longB','moving')
OPTIONS=[[-1]+list(range(i,i+w)) for i,w in zip(START,WIDTH)]


def compile_scan():
    env=dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    subprocess.run(['clang++','-std=c++17','-O3',HERE/'all.cpp','-o',EXE],check=True,env=env)


def all_tests(ct,check):
    packet=b''.join(bytes([len(r),0,*r[1:]]) for r in ct)
    data=subprocess.check_output([EXE,str(int(check))],input=packet)
    out=[{} for _ in range(4)]
    for line in data.splitlines():
        k,p,a,q,b,r,c,*counts=map(int,line.split())
        loc=((p,a),(q,b),(r,c))
        assert loc not in out[k]
        out[k][loc]=counts
    if check:
        fixed=list(evaluate(ct))
        for k in (0,1):
            assert out[2+k]=={row[0]:row[1+k] for row in fixed if any(row[1+k])}
    return out[:2]


def moving(l,a,i,arm):
    tx,org,p,t,key=make(l,a,i,'anywhere')
    if arm=='moving':
        texts=[row[:] for row in tx]
        first=next(iter(org))
        rng=stream('anywhere',l,a,i,'changes')
        while True:
            cuts=[rng.choice(v[1:]) for v in OPTIONS]
            if len(set(cuts))==3:
                break
        for q,s,n,h in zip(org,START,WIDTH,cuts):
            u,v=org[q]+s-1,org[first]+s-1
            texts[q][u:u+n]=tx[first][v:v+n]
            change(texts,q,org[q]+h,len(L.TEXT[l][1]),rng)
    else:
        texts=variant(tx,org,p,t,arm,l,a,i,'anywhere')
        cuts=None
    return model.encode(texts,key),tuple(org.items()),cuts


def truth(ct,loc,cuts):
    for i,j in PAIRS:
        rows=[bytes(ct[p][c:c+51]) for p,c in loc]
        out=create_string_buffer(1)
        lib.pairs(rows[i],rows[j],*bounds(i,j),(c_int*1)(cuts[i]),1,(c_int*1)(cuts[j]),1,out)
        assert out.raw==b'\x02'


def describe(result):
    locs=[{alignment(dict(l)) for l in result if result[l][k]} for k in range(4)]
    return dict(placements=len(result),alignments=len(set.union(*locs)),
                alignments_per_cost=list(map(len,locs)),
                patterns=[sum(r[i] for r in result.values()) for i in range(4)],
                placements_per_cost=[sum(bool(r[i]) for r in result.values()) for i in range(4)],
                minimum=next((k for k in range(4) if locs[k]),None))


def run(arg):
    l,a,n=arg
    summary={}
    for i in range(100):
        truth(*moving(l,a,i,'moving'))
    for arm in ARMS:
        info=[]
        for i in range(n):
            ct,loc,cuts=moving(l,a,i,arm)
            weak,strong=all_tests(ct,i==0)
            if cuts:
                assert strong[loc][3]
            info.append(dict(**describe(strong),
                             aligned=any(alignment(dict(z))==alignment(dict(loc)) for z in strong)))
        summary[arm]=info
        print(l,a,arm,len(info),sum(r['alignments']>0 for r in info),flush=True)
    return l+str(a),summary


if __name__=='__main__':
    begin=time.monotonic()
    compile_scan()
    t=time.monotonic()
    trial=all_tests(moving('EN',50,'timing','moving')[0],False)
    elapsed=time.monotonic()-t
    n=12 if elapsed<=5 else 1
    print('trial',elapsed,n,describe(trial[1]),flush=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        stats=dict(pool.map(run,[(l,a,n) for l,a in CELLS]))
    eye=all_tests(L.EYES,True)
    result=[]
    for group in eye:
        named={k:v for k,v in group.items() if alignment(dict(k))==EYE}
        info=dict(all=describe(group),winner=describe(named))
        print(info)
        info['by_alignment']=[(k,describe({l:v for l,v in group.items() if alignment(dict(l))==k}))
                              for k in sorted({alignment(dict(l)) for l in group})][:100]
        result.append(info)
    options=Counter(sum(v!=-1 for v in t) for t in product(*OPTIONS)
                    if len({v for v in t if v!=-1})==sum(v!=-1 for v in t))
    save('anywhere',dict(seconds=round(time.monotonic()-begin,3),menu=options,
                         trials=sum(options.values())*menu(),trial_seconds=elapsed,n=n,
                         eye=result,cells=stats))
