"""Minimum exceptions in the one-exchange relaxation, with integral optimality checks."""
from itertools import combinations
import json
from time import monotonic
import warnings

import numpy as np
from scipy import sparse
from scipy.optimize import linprog, OptimizeWarning

from sun import load, OUT, forward, SEG, books

warnings.filterwarnings('ignore',category=OptimizeWarning,message='Unrecognized options.*threads.*')


def demand(rows,n):
    d = np.zeros((max(map(len,rows)),n),dtype=np.int32)
    for row in rows:
        np.add.at(d,(np.arange(len(row)),row),1)
    return d


def solve(d,k,mode,b=1):
    """y_t = resident cards, z_t = arrivals. Project out stays and departures."""
    T,n = d.shape
    if mode=='before':
        return solve(np.vstack([np.zeros(n,dtype=int),d]),k,'after',b)[1:]
    m = T*n
    sums = sparse.kron(sparse.eye(T),np.ones(n))
    changes = sparse.diags([1.,-1.],[0,-n],shape=(m,m),format='csr')[n:]
    eq = sparse.hstack([sums,sparse.csr_matrix((T,m-n))])
    ub = sparse.bmat([[changes,-sparse.eye(m-n)],[None,sums.tocsr()[1:,n:]]])
    bounds = np.tile([0,1],(2*m-n,1))
    if mode=='after':
        bounds[:n] = (np.arange(n)<k)[:,None]
    r = linprog(np.r_[-d.ravel(),np.zeros(m-n)],ub,np.r_[np.zeros(m-n),np.full(T-1,b)],
                eq,np.full(T,k),bounds=bounds,method='highs-ds',options={'threads':1})
    assert r.success,r.message
    y = r.x[:m].reshape(d.shape)
    assert np.abs(y-y.round()).max()<1e-7
    return y.round().astype(int)


def certify(d,k,mode,y,b=1):
    """Independently construct residual network. A negative cycle would improve flow."""
    if mode=='before':
        y = np.vstack([np.arange(d.shape[1])<k,y])
        d = np.vstack([np.zeros(d.shape[1],dtype=int),d])
    if mode!='free':
        assert np.array_equal(y[0],np.arange(d.shape[1])<k)
    assert set(np.unique(y))<={0,1} and all(y.sum(axis=1)==k)
    T,n = d.shape
    src = 2*T*n+2*T
    dst = src+1
    edges = []
    def arc(u,v,c,flow,cap=1):
        assert 0<=flow<=cap
        if flow<cap:
            edges.append((u,v,c))
        if flow:
            edges.append((v,u,-c))
    for j in range(n):
        if mode=='free':
            arc(src,j,0,y[0,j])
        arc((2*T-1)*n+j,dst,0,y[-1,j])
    for t in range(T):
        bus = 2*T*n+2*t
        if t:
            arc(bus,bus+1,0,int(np.maximum(0,y[t]-y[t-1]).sum()),b)
        for j in range(n):
            u = 2*t*n+j
            a = y[t,j]
            arc(u,u+n,-d[t,j],a)
            if t:
                z = y[t-1,j]
                arc(u-n,u,0,a*z)
                arc(u-n,bus,0,z*(1-a))
                arc(bus+1,u,0,a*(1-z))
    # Integer distances from a virtual zero-cost source. Prove all reduced costs >=0.
    u,v,w = np.array(edges,dtype=np.int64).T
    p = np.zeros(dst+1,dtype=np.int64)
    active = np.ones(len(p),bool)
    idx = np.argsort(u)
    u,v,w = u[idx],v[idx],w[idx]
    cut = np.searchsorted(u,np.arange(dst+2))
    for _ in range(len(p)):
        if active.sum()>len(p)//8:
            i = slice(None)
        else:
            lo,hi = cut[:-1][active],cut[1:][active]
            spans = hi-lo
            i = np.repeat(lo-spans.cumsum()+spans,spans)+np.arange(spans.sum())
        old = p.copy()
        np.minimum.at(p,v[i],old[u[i]]+w[i])
        active = p<old
        if not active.any():
            break
    assert (w+p[u]-p[v]).min()>=0
    return int((d*(1-y)).sum())


def tiny():
    rng = np.random.default_rng(int.from_bytes(__import__('hashlib').sha256(b'W579|tiny|0').digest(),'big'))
    for i in range(24):
        n = 4+i%4
        k = 1+i%(n-1)
        d = rng.integers(0,4,(6,n))
        states = list(map(frozenset,combinations(range(n),k)))
        for mode in ('before','after','free'):
            scores = {a:0 for a in states if mode=='free' or a==states[0]}
            for t,row in enumerate(d):
                scores = {a:sum(row[j] for j in a)+max(v for z,v in scores.items()
                          if len(a-z)<=1) for a in states if any(len(a-z)<=1 for z in scores)
                          and (t or mode!='after' or a==states[0])}
            y = solve(d,k,mode)
            assert certify(d,k,mode,y)==d.sum()-max(scores.values())


def run():
    start = monotonic()
    tiny()
    rows = [r[1:] for r in load().values()]
    d = demand(rows,83)
    for K in books():
        for arm,f in zip(('before','after'),forward(SEG)):
            v = demand([f[np.arange(len(r)),list(book[:len(r)])] for r,book in zip(rows,K)],83)
            assert certify(v,30,arm,solve(v,30,arm))==0
    results = {}
    def get(k,mode):
        a = results.setdefault(k,{})
        if mode not in a:
            y = solve(d,k,mode)
            a[mode] = certify(d,k,mode,y)
            print(k,mode,a[mode],flush=True)
        return a[mode]
    for k in (26,30,36,42,50):
        for mode in ('free','before','after'):
            get(k,mode)
        results[k]['static_free'] = int(np.sort(d.sum(axis=0))[:-k].sum())
        results[k]['unlimited'] = int(np.sort(d,axis=1)[:,:-k].sum())
    lo,hi = 0,83
    while hi-lo>1:
        mid = (lo+hi)//2
        if get(mid,'free'):
            lo = mid
        else:
            hi = mid
    out = dict(minimum=hi,exceptions=results,seconds=monotonic()-start)
    (OUT/'capacity.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


if __name__=='__main__':
    run()
