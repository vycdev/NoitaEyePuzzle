"""Follow-up F. Keep the 15 cross-panel raw triple pairs in two order tests."""
import ctypes as ct
from collections import Counter
import itertools as it
import json
from random import Random
import time
import numpy as np
from replay import read_eyes, positions
from selector import streams, recount, spectrum
from screen import BULK, OUT, LENS, CELLS, PAIRS, group, holm, nulls, digest, tail, write

lib=ct.CDLL(str((BULK/'conditioned.so').resolve()))
lib.sample.argtypes=[ct.c_int]*2+[ct.c_void_p]*3+[ct.c_int,ct.c_uint64,ct.c_void_p,ct.c_void_p]
lib.sample.restype=ct.c_int
lib.inclusive.argtypes=[ct.c_int]*2+[ct.c_void_p]*4
lib.inclusive.restype=None
BND=np.cumsum([0]+LENS,dtype=np.int32)


def euler_example():
    edges=[(0,1),(1,0),(0,1),(1,2),(2,0),(0,2)]
    def walk(order):
        return all(edges[a][1]==edges[b][0] for a,b in zip(order,order[1:]))
    direct={seq for seq in it.permutations(range(6)) if edges[seq[0]][0]==0 and walk(seq)}
    outgoing=[[k for k,e in enumerate(edges) if e[0]==v] for v in range(3)]
    accepted=[]
    for perm in it.product(*(it.permutations(seq) for seq in outgoing)):
        path=[]
        x=0
        lists=list(map(list,perm))
        while lists[x]:
            k=lists[x].pop()
            path.append(k)
            x=edges[k][1]
        if len(path)==6:
            accepted.append(tuple(path))
    assert set(accepted)==direct and len(direct)==len(accepted)>1
    return len(direct)


def prep(w):
    glue=np.zeros(sum(LENS),np.uint8)
    hist=[Counter(zip(x,x[1:],x[2:])) for x in w]
    matches=0
    for i,j in PAIRS:
        matches+=sum(n*hist[j][k] for k,n in hist[i].items())
    assert matches==15
    for p,x in enumerate(w):
        others=set().union(*(set(row) for i,row in enumerate(hist) if i!=p))
        for t in range(1,len(x)-1):
            if tuple(x[t-1:t+2]) in others:
                glue[BND[p]+t]=1
    return glue


def sample(mode,orig,glue,seed):
    draw=np.zeros((10000,len(orig)),np.uint8)
    draw[0]=orig
    stats=np.zeros(10,np.int64)
    result=lib.sample(mode,9999,orig.ctypes.data,BND.ctypes.data,glue.ctypes.data,15,seed,
                      draw[1:].ctypes.data,stats.ctypes.data)
    assert result==9999,result
    return draw,stats.tolist()


def verify(draw,glue,mode):
    shared_markers=[]
    # Validate raw card counts and raw bigram or coordinate invariants on all
    # packets, also check every merged path and cross-panel intersection.
    for begin,end in zip(BND,BND[1:]):
        x=draw[:,begin:end].astype(np.int32)
        assert np.all(np.sort(x,axis=1)==np.sort(x[0]))
        assert (x[:,:-1]!=x[:,1:]).all()
        fixed=glue[begin:end]
        if not mode:
            pin=np.convolve(fixed,[1,1,1],mode='same')>0
            assert np.all(x[:,pin]==x[0,pin])
        else:
            assert np.all(x[:,[0,-1]]==x[0,[0,-1]])
            edges=np.sort(83*x[:,:-1]+x[:,1:],axis=1)
            assert np.all(edges==edges[0])
        b=0
        for e in range(1,end-begin):
            if not fixed[e]:
                if e>b+1:
                    word=x[0,b:e+1]
                    loc=np.lib.stride_tricks.sliding_window_view(x,len(word),axis=1)
                    occ=(loc==word).all(axis=2).sum(axis=1)
                    assert (occ>=occ[0]).all()
                b=e
        shared_markers.append(6889*x[:,:-2]+83*x[:,1:-1]+x[:,2:])
    # All cross-panel coincidences by independent panel Counters.
    refs=None
    for r in range(len(draw)):
        c=[Counter(x[r].tolist()) for x in shared_markers]
        common=[{k:c[i][k]*c[j][k] for k in c[i].keys() & c[j].keys()} for i,j in PAIRS]
        if r==0:
            refs=common
        assert common==refs


def inclusive(w,m,moving):
    x=np.ascontiguousarray(w,dtype=np.uint8)
    maps=np.ascontiguousarray(m,dtype=np.uint8)
    n=len(x) if moving else len(maps)
    assert x.shape==((n,802) if moving else (802,))
    assert maps.shape==((83,) if moving else (n,83))
    y=np.zeros(n,np.int32)
    lib.inclusive(n,int(moving),x.ctypes.data,BND.ctypes.data,maps.ctypes.data,y.ctypes.data)
    return y


def describe(y):
    return dict(observed=int(y[0]),p=tail(y),mean=float(y[1:].mean()),
                interval=np.quantile(y[1:],[.025,.975]).tolist(),ties=int((y[1:]==y[0]).sum()),
                sha256=digest(y.tobytes()))


def main():
    t=time.perf_counter()
    w=[x[26:] for x in read_eyes()]
    orig=np.array(sum(w,[]),np.uint8)
    glue=prep(w)
    inv=np.array(positions(),np.uint8)
    d=np.argsort(inv[0]).tolist()
    b=json.loads((OUT/'inclusive.json').read_text())['settings']
    rng=Random(702)
    rng.seed('W702 paths '+str(rng.getrandbits(256)))
    out=dict(euler_count=euler_example(),joined=int(glue.sum()),
             pinned=int((np.convolve(glue,[1,1,1],mode='same')>0).sum()))
    rows={}
    for mode,name in enumerate(['fixed','trails']):
        draw,stats=sample(mode,orig,glue,rng.getrandbits(64))
        verify(draw,glue,mode)
        out[name]=dict(attempts=stats,sha256=digest(draw.tobytes()))
        for cell in CELLS:
            for index,deck in enumerate(('D','D9')):
                key=deck+'_%s_%s'%cell
                lab=group(cell)[inv[index]]
                y=inclusive(draw,lab,True)
                assert y[0]==b[key]['total']
                for i in [0,1,702,9999]:
                    assert recount(np.split(draw[i],BND[1:-1]),lab).sum()==y[i]
                rows.setdefault(key,{})[name]=describe(y)
        print(name,stats,time.perf_counter()-t,flush=True)
    # A fresh, larger series. Calculate all eight ranks, including D9.
    old=nulls(Random(streams()[1][2]),d,9999)
    fresh=nulls(Random(rng.getrandbits(64)),d,99999)
    for cell in CELLS:
        m=group(cell)
        null=inclusive(orig,m[fresh],False)
        prev=inclusive(orig,m[old],False)
        for index,deck in enumerate(('D','D9')):
            key=deck+'_%s_%s'%cell
            n=b[key]['total']
            assert tail(np.r_[n,prev])==b[key]['heads']['p']
            assert digest(spectrum(w,m[np.vstack((inv[index],old))])[0].tobytes())==b[key]['heads']['sha256']
            rows[key]['heads']=describe(np.r_[n,null])
    corrected=iter(holm([r[k]['p'] for r in rows.values() for k in ['fixed','trails']]))
    for (key,row),adj in zip(rows.items(),holm([r['heads']['p'] for r in rows.values()])):
        row['fixed']['holm16']=next(corrected)
        row['trails']['holm16']=next(corrected)
        row['heads']['holm8']=adj
        print(key,[(r['p'],round(r['mean'],3)) for r in row.values()],adj)
    out.update(settings=rows,seconds=time.perf_counter()-t)
    write('conditioned.json',out)


if __name__=='__main__':
    main()
