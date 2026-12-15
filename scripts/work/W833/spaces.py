"""All ordered pairs of length-five panels, via nested spaces. No Eye inputs."""
from collections import Counter
from functools import lru_cache
from itertools import product
from math import comb,gcd
from pathlib import Path
import json
import time
import numpy as np

OUT=Path('results/work/W833')

def residual(basis,vector,q):
    r=list(vector)
    for row in basis:
        col=next(i for i,x in enumerate(row) if x)
        if r[col]:
            r=[(v-r[col]*x)%q for v,x in zip(r,row)]
    return tuple(r)

@lru_cache(None)
def extend(basis,v,q):
    r=residual(basis,v,q)
    if not any(r): return basis
    col=next(i for i,x in enumerate(r) if x)
    pivot=pow(r[col],-1,q)
    unit=tuple(pivot*y%q for y in r)
    rows=[tuple((v-a[col]*x)%q for v,x in zip(a,unit)) for a in basis]+[unit]
    return tuple(sorted(rows,key=lambda a:next(i for i,x in enumerate(a) if x)))

@lru_cache(None)
def flags(q):
    counts=Counter()
    example={}
    for packet in product(range(q),repeat=8):
        a,b,c,d,e,f,g,h=packet
        W=extend(extend(((1,1,1,1),),(0,a,0,e),q),(0,b,0,f),q)
        V=extend(extend(W,(a,c,e,g),q),(b,d,f,h),q)
        counts[W,V]+=1
        example.setdefault((W,V),packet)
    assert sum(counts.values())==q**8
    return [(W,V,n,example[W,V]) for (W,V),n in counts.items()]

@lru_cache(None)
def quotient(q,W,V):
    # Enumerate vectors in V and label their cosets by projective direction.
    # In dimension one, just distinguish zero from nonzero.
    dim=len(V)-len(W)
    assert dim in (0,1,2)
    reps=np.asarray(list(product(range(q),repeat=len(V))))@np.array(V)%q
    labels=[]
    lookup={():0}
    for v in reps.tolist():
        s=residual(W,v,q)
        if not any(s): key=()
        else:
            k=pow(next(x for x in s if x),-1,q)
            key=tuple(k*x%q for x in s)
        labels.append(lookup.setdefault(key,len(lookup)))
    n=len(lookup)
    assert n==(1,2,q+2)[dim]
    i,j=np.indices((n,n))
    allowed=[np.ones((n,n),dtype=bool),(i+j)>0,(i*j>0)&(i!=j)][dim]
    return reps,np.array(labels),allowed

def unions(m,codes,types,compatible):
    # Exact supports -> numbers contained in each chart -> exact unions.
    counts=np.bincount((types<<m)+codes,minlength=len(compatible)<<m).reshape(len(compatible),-1)
    for j in range(m):
        block=counts.reshape(len(compatible),-1,2,1<<j)
        block[:,:,1]+=block[:,:,0]
    both=((compatible@counts)*counts).sum(axis=0)
    for j in reversed(range(m)):
        block=both.reshape(-1,2,1<<j)
        block[:,1]-=block[:,0]
    assert both.min()>=0
    return both

def by_space(m,f,g,mass):
    q=m//2
    x,a,U=quotient(2,*f[:2])
    y,b,V=quotient(q,*g[:2])
    rows=(y[None,:,:]+q*((x[:,None,:]-y[None,:,:])%2)).reshape(-1,4)
    masks=np.bitwise_or.reduce(1<<rows,axis=1)
    types=(a[:,None]*len(V)+b[None,:]).ravel()
    allowed=np.kron(U,V).astype(np.int64)
    hist=unions(m,masks,types,allowed)
    total=int(hist.sum())
    factor,r=divmod(mass,total)
    assert r==0 and factor>0
    return hist*factor

@lru_cache(None)
def raw_design(m):
    cur=np.asarray([(a,b) for a,b in product(range(m),repeat=2) if gcd(a,b,m)==1])
    cross=cur[:,0,None]*cur[None,:,1]-cur[:,1,None]*cur[None,:,0]
    legal=(np.gcd(cross,m)==1).astype(np.int64)
    return cur,np.asarray(list(product(range(m),repeat=3))),legal

def by_key(m,f,g):
    # Explicit primitive current coefficients, every previous row and shift,
    # no field normalization or types from the quotient calculation.
    q=m//2
    raw=[next(i for i in range(m) if i%2==x and i%q==y) for x,y in zip(f[-1],g[-1])]
    cur,rest,allowed=raw_design(m)
    masks=np.zeros((len(cur),len(rest)),dtype=np.int64)
    for j in range(0,8,2):
        u,v=(0,0) if j%4==0 else raw[j-2:j]
        vals=(cur@raw[j:j+2])[:,None]+(rest@[u,v,1])[None,:]
        masks|=1<<(vals%m)
    types=np.repeat(np.arange(len(cur)),len(rest))
    return unions(m,masks.ravel(),types,allowed)

def check(m):
    start=time.perf_counter()
    q=m//2
    mass=6*(q*q-1)*(q*q-q)*m**6
    base=[0]*(m+1); widths=base.copy(); forced=base.copy(); keys=base.copy()
    cnt=np.array([i.bit_count() for i in range(1<<m)])
    ends=np.array([(1<<a)|(1<<b) for a,b in product(range(m),repeat=2)])
    sizes=cnt[ends[:,None]|np.arange(1<<m)]
    ways=np.array([(sizes==k).sum(axis=0) for k in range(m+1)])
    comparisons=0
    for f,g in product(flags(2),flags(q)):
        n=f[2]*g[2]
        row=by_space(m,f,g,mass)
        direct=by_key(m,f,g)
        assert np.array_equal(row,direct) and int(row.sum())==mass
        comparisons+=1
        ix=np.flatnonzero(row)
        least=int(cnt[ix].min())
        base[least]+=n
        best=np.bincount(sizes[:,ix].min(axis=1),minlength=m+1)
        for k,amount in enumerate(ways@row):
            widths[k]+=int(best[k])*n
            keys[k]+=int(amount)*n
            if k>least: forced[k]+=int(best[k])*n
    assert sum(base)==m**8 and sum(widths)==m**10
    for k in range(m+1):
        words=comb(m,k)*sum((-1)**i*comb(k,i)*(k-i)**10 for i in range(k+1))
        assert keys[k]==mass*words
    core=dict(before_endpoints=base,minimum=widths,raised_to=forced,key_counts=keys,legal_per_packet=mass)
    if m==6:
        saved=json.loads((OUT/'all_tiny.json').read_bytes())
        assert all(saved[k]==v for k,v in core.items())
    print(m,len(flags(2)),len(flags(q)),comparisons,core,flush=True)
    return dict(core,field_groups=[len(flags(2)),len(flags(q))],comparisons=comparisons,
                wall_s=time.perf_counter()-start)

if __name__=='__main__':
    assert __debug__
    small=check(6)
    large=check(10)
    (OUT/'spaces.json').write_text(json.dumps(dict(six=small,ten=large,cpu_s=time.process_time()),indent=1)+'\n')
