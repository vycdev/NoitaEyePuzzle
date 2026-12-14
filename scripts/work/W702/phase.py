"""Follow-up C. A common cut, with all cuts included in each null."""
import ctypes as ct
import json
from random import Random
import sys
import time
import numpy as np
from screen import (ALPHA, BULK, CELLS, INC, LENS, OUT, SLOT, books, decks_checked,
                    digest, emit, eye, group, head, holm, inverse, matching, nulls,
                    score, tail, write)

LIB=ct.CDLL(str((BULK/'phase.so').resolve()))
LIB.phase.argtypes=[ct.c_int]+[ct.c_void_p]*6
LIB.phase.restype=None


def seeds():
    rng=Random(702)
    # Domain separate cut origins from the selector and primary streams.
    rng.seed('W702 cuts '+str(rng.getrandbits(256)))
    return [rng.getrandbits(64) for _ in range(5)]


def orbits(cell):
    g=group(cell)
    f=g[(SLOT[None,:]-SLOT[:,None])%83]
    rev=g[(SLOT[:,None]-SLOT[None,:])%83]
    def signature(x):
        return (x[:,None]==x).tobytes()
    seen={signature(x):k for k,x in enumerate(f)}
    assert len(seen)==83
    aliases=[seen[signature(x)] for x in rev]
    assert len(set(aliases))==83
    return np.ascontiguousarray(f),aliases


def allcuts(w,inv,f):
    n=len(inv)
    x=np.ascontiguousarray(np.concatenate(w),dtype=np.uint8)
    sizes=np.array(list(map(len,w)),dtype=np.int32)
    assert sizes.tolist()==LENS and x.max()<83
    assert inv.flags.c_contiguous and inv.shape==(n,83) and inv.dtype==np.uint8
    totals=np.zeros((n,83),dtype=np.int32)
    trimmed=np.zeros_like(totals)
    LIB.phase(n,*[a.ctypes.data for a in [x,sizes,inv,f,totals,trimmed]])
    return totals,trimmed


def verify(w,inv,f,y,z,indices):
    verified=[]
    for i in indices:
        maps=f[:,inv[i]]
        x=score(w,maps)
        assert np.array_equal(y[i],x.sum(1))
        assert np.array_equal(z[i],x.sum(1)-(x@INC.T).max(1))
        verified.append(x)
    return verified


def packet(rng,a,layout,book):
    starts=[rng.randrange(len(book)+1-n) for n in LENS]
    perm=list(range(a))
    rng.shuffle(perm)
    slot={ch:np.flatnonzero(layout==j).tolist() for ch,j in zip(ALPHA[a],perm)}
    v=[]
    for k,n in zip(starts,LENS):
        path=[]
        for ch in book[k:k+n]:
            options=[i for i in slot[ch] if not path or path[-1]!=i]
            path.append(rng.choice(options))
        v.append(path)
    return v


def calibration(idx):
    t=time.perf_counter()
    cell=CELLS[idx]
    rng=Random(seeds()[idx])
    d,_=decks_checked()
    f,aliases=orbits(cell)
    book=books()[cell[0]]
    rows=[]
    for rep in range(64):
        shift=rng.randrange(83)
        paths=packet(rng,cell[0],f[shift],book)
        sham=head(rng,d)
        inv=np.vstack((inverse([d]),nulls(rng,d,999)))
        r=[shift]
        for b in (d,sham):
            w=emit(b,paths)
            y,z=allcuts(w,inv,f)
            verify(w,inv,f,y,z,[0,1] if rep==0 else [0])
            total=y.max(1)
            r.extend([int(y[0,shift]),int(total[0]),tail(total),
                      int((y[0]==total[0]).sum()),digest(y.tobytes())])
        rows.append(r)
    flags=[sum(r[k]<=.0025 for r in rows) for k in (3,8)]
    recovered=[sum(r[1]==r[2] and (ties or r[4]==1) for r in rows) for ties in [False,True]]
    result=dict(cell=cell,seed=seeds()[idx],flags=flags,qualified=flags[0]>=48 and flags[1]<=4,
                unique_or_any_max=recovered,reverse_aliases=aliases,rows=rows,
                seconds=time.perf_counter()-t)
    write(f'cuts_{idx}.json',result)
    print(cell,flags,recovered,result['seconds'],flush=True)


def stat(x):
    return dict(n=int(x[0]),p=tail(x),mean=float(x[1:].mean()),
                quantiles=np.quantile(x[1:],[.025,.5,.975,.999],method='inverted_cdf').tolist())


def compare():
    t=time.perf_counter()
    tests=[json.loads((OUT/f'cuts_{i}.json').read_text()) for i in range(4)]
    d,d9=decks_checked()
    w=eye(d)
    old=json.loads((OUT/'eyes.json').read_text())['settings']
    rng=Random(seeds()[-1])
    inv=np.vstack((inverse([d,d9]),nulls(rng,d,9999)))
    out={}
    aliases=set()
    for i,cell in enumerate(CELLS):
        f,_=orbits(cell)
        y,z=allcuts(w,inv,f)
        raw=verify(w,inv,f,y,z,[0,1,2,501,5000,10000])
        for j,b in enumerate(['D','D9']):
            key=b+'_%s_%s'%cell
            for v in f[:,inv[j]]:
                aliases.add(np.packbits(v[:,None]==v).tobytes())
            assert y[j,0]==old[key]['total']['n']
            hi=int(y[j].argmax())
            x=raw[j][hi]
            out[key]=dict(qualified=tests[i]['qualified'],
                          maxima=stat(np.r_[y[j].max(),y[2:].max(1)]),
                          trimmed=stat(np.r_[z[j].max(),z[2:].max(1)]),
                          origin=hi,ties=np.flatnonzero(y[j]==y[j,hi]).tolist(),
                          pairs=x.tolist(),matching=matching(x),counts=y[j].tolist(),
                          delete_largest=z[j].tolist(),shuffle_hash=digest(y[2:].tobytes()))
    for r,p in zip(out.values(),holm([s['maxima']['p'] for s in out.values()])):
        r['maxima']['holm8']=p
    for key,r in out.items():
        r['passes']=bool(key.startswith('D_') and r['qualified'] and
                         r['maxima']['holm8']<=.01 and len(r['matching'])>=3 and
                         r['maxima']['n']>out[key.replace('D_','D9_')]['maxima']['n'])
        print(key,r['maxima'],r['ties'],r['matching'],r['passes'])
    write('cuts_eyes.json',dict(settings=out,partitions=len(aliases),seconds=time.perf_counter()-t))


if __name__=='__main__':
    if sys.argv[1]=='compare':
        compare()
    else:
        for i in sys.argv[1:]:
            calibration(int(i))
