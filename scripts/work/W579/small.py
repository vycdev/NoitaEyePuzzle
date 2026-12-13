"""Simultaneous bank & naming relaxation with independent label prices per slot."""
from itertools import permutations
import json
from time import monotonic

import numpy as np
from scipy import sparse
from scipy.optimize import linprog
from prices import tensor, UNIT, verify
from sun import ORDERS, T, SEG, OUT, load, locations, forward, books, rng


def reduced(d,k):
    n = len(d)
    row,col,val,rhs = [],[],[],[]
    active = []
    # sum_r positive_part(D(j,r,c)-A(j,r)) is the maximum over subsets of
    # visited ranks. Eliminate c first by taking the highest count in a subset.
    for j in range(n):
        sites = np.flatnonzero(d[j].sum(axis=1))
        m = len(sites)
        subsets = np.arange(1,1<<m)[:,None]>>np.arange(m)&1
        demands = (subsets@d[j,sites]).max(axis=1)
        for mask,h in zip(subsets,demands):
            idx = np.flatnonzero(mask)
            col.append(j)
            col.extend(n+len(active)+idx)
            row.extend([len(rhs)]*(1+len(idx)))
            val.extend([-1]*(1+len(idx)))
            rhs.append(-int(h))
        active.extend((j,int(r)) for r in sites)
    # top-k epigraph
    start = n+len(active)
    for i,(j,r) in enumerate(active):
        row.append(len(rhs)+r)
        col.append(n+i)
        val.append(1)
    for r in range(n):
        row.extend([len(rhs)]*2)
        col.extend([start+r,start+n])
        val.extend([-1,-1])
        rhs.append(0)
    mat = sparse.csr_matrix((val,(row,col)),shape=(len(rhs),start+n+1))
    costs = np.r_[np.ones(n),np.zeros(len(active)),np.ones(n),k]
    ans = linprog(costs,mat,rhs,method='highs-ds',options={'threads':1})
    assert ans.success,ans.message
    a = np.zeros((n,n),dtype=np.int64)
    for i,(j,r) in enumerate(active):
        a[j,r] = max(0,round(UNIT*ans.x[n+i]))
    w = np.maximum(0,d.astype(np.int64)*UNIT-a[:,:,None]).sum(axis=1)
    u = w.max(axis=1)
    value = int(np.sort(a.sum(axis=0))[-k:].sum()+u.sum())
    assert abs(ans.fun-value/UNIT)<.1
    return dict(bound=value//UNIT,numerator=value,unit=UNIT,k=k,
        A=[[int(i),int(j),int(a[i,j])] for i,j in zip(*a.nonzero())],
        B=[],u=u.tolist(),v=[0]*n)


def main():
    start = monotonic()
    g = rng('reduced',0)
    for i in range(24):
        n = 4+i%4
        k = 1+i%(n-1)
        f = np.array([g.sample(range(n),n) for _ in range(9)])
        rows = [g.choices(range(n),k=9) for _ in range(3)]
        d = tensor(f,rows)
        exact = max(sum(sorted(d[range(n),:,p].sum(axis=0))[-k:]) for p in permutations(range(n)))
        cert = reduced(d,k)
        verify(cert,f.argsort(axis=1).tolist(),rows)
        assert exact<=cert['bound']
    for i,K in enumerate(books()):
        f = forward(SEG)[i]
        lab = np.array(g.sample(range(83),83))
        allowed = np.array(g.sample(range(83),30))
        rows = [lab[f[np.arange(T),allowed[list(r[:T])]]].tolist() for r in K[:9]]
        cert = reduced(tensor(f,rows),30)
        verify(cert,locations(SEG)[i].tolist(),rows)
        assert cert['bound']>=9*T  # Label reuse may count the same cell twice.
        print('raw plant bound',cert['bound'],flush=True)
    rows = [r[1:] for r in load().values()]
    data = []
    for order in ORDERS:
        for f,loc in zip(forward(order),locations(order)):
            cert = reduced(tensor(f,rows),30)
            verify(cert,loc.tolist(),rows)
            data.append(cert)
            if len(data)%40==0:
                print(len(data),monotonic()-start,flush=True)
    bounds = [x['bound'] for x in data]
    selected = {i:data[i] for i in (0,1,bounds.index(min(bounds)),bounds.index(max(bounds)))}
    result = dict(seconds=monotonic()-start,ceilings=bounds,selected=selected)
    (OUT/'small.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    print(result['seconds'],bounds[:2],min(bounds),max(bounds),sum(v<845 for v in bounds))


if __name__=='__main__':
    main()
