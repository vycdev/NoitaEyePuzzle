"""Small dual retaining both sides of the permutation for every event order."""
from itertools import permutations
import json
from time import monotonic

import numpy as np
from scipy import sparse
from scipy.optimize import linprog, linear_sum_assignment
from prices import tensor, UNIT, verify
from sun import ORDERS, T, SEG, OUT, load, locations, forward, books, rng


def assign(w):
    # The row and column prices, alone, suffice for verification.
    n = len(w)
    _,perm = linear_sum_assignment(w,maximize=True)
    u = w[np.arange(n),perm]
    v = np.zeros(n,dtype=np.int64)
    for _ in range(n):
        nxt = (w-(u-v[perm])[:,None]).max(axis=0)
        if np.array_equal(nxt,v):
            break
        v = nxt
    u = u-v[perm]
    assert np.all(u[:,None]+v>=w) and min(v)>=0 and min(u)>=0
    return u,v


def solve(d,k):
    n = len(d)
    j,r,c = np.nonzero(d)
    value = d[j,r,c]
    active,num = np.unique(n*j+r,return_inverse=True)
    nc = len(active)
    h = nc+3*n
    costs = np.r_[np.zeros(nc),np.ones(3*n),k]
    col = np.arange(nc)
    l = np.arange(n)
    base = sparse.coo_matrix((np.r_[np.ones(nc),-np.ones(n*2)],
                              (np.r_[active%n,l,l],np.r_[col,nc+2*n+l,np.full(n,h)])),
                              shape=(n,h+1)).tocsr()
    matrices = [base]
    rhs = [np.zeros(n)]
    def add(selected,violated):
        part = selected & violated[j,c]
        if not part.any():
            return
        ids,mapto = np.unique(j[part]*n+c[part],return_inverse=True)
        a = np.arange(len(ids))
        rows = np.r_[a,a,mapto]
        cols = np.r_[nc+ids//n,nc+n+ids%n,num[part]]
        matrices.append(sparse.coo_matrix((-np.ones(len(rows)),(rows,cols)),
                                           shape=(len(ids),h+1)).tocsr())
        rhs.append(-np.bincount(mapto,weights=value[part]))
    allpairs = np.ones((n,n),dtype=bool)
    add(value>0,allpairs)
    mean = d.sum(axis=2)/n
    for fraction in (.5,1.0,1.5):
        cut = value>mean[j,r]*fraction
        varies = np.zeros((n,n),bool)
        varies[j[~cut],c[~cut]] = True
        add(cut,varies)
    best = None
    scaled = UNIT*d.astype(np.int64)
    for it in range(5):
        ans = linprog(costs,sparse.vstack(matrices),np.concatenate(rhs),
                      method='highs-ds',options={'threads':1})
        assert ans.success,ans.message
        a = np.zeros((n,n),dtype=np.int64)
        a[active//n,active%n] = np.maximum(0,(UNIT*ans.x[:nc]).round().astype(np.int64))
        w = np.maximum(0,scaled-a[:,:,None]).sum(axis=1)
        u,v = assign(w)
        total = int(np.sort(a.sum(axis=0))[-k:].sum()+u.sum()+v.sum())
        if best is None or total<best['numerator']:
            best = dict(bound=total//UNIT,numerator=total,unit=UNIT,k=k,
                        A=[[int(i),int(b),int(a[i,b])] for i,b in zip(*a.nonzero())],
                        B=[],u=u.tolist(),v=v.tolist())
        violated = w/UNIT>ans.x[nc:nc+n,None]+ans.x[None,nc+n:nc+2*n]+1e-5
        if not violated.any() or (n==83 and best['bound']<845):
            break
        add(value*UNIT>a[j,r],violated)
    best['rounds'] = it+1
    return best


def main():
    start = monotonic()
    g = rng('exclusive',0)
    for i in range(24):
        n = 4+i%4
        k = 1+i%(n-1)
        f = np.array([g.sample(range(n),n) for _ in range(9)])
        rows = [g.choices(range(n),k=9) for _ in range(3)]
        d = tensor(f,rows)
        exact = max(sum(sorted(d[range(n),:,p].sum(axis=0))[-k:]) for p in permutations(range(n)))
        cert = solve(d,k)
        verify(cert,f.argsort(axis=1).tolist(),rows)
        assert exact<=cert['bound']
    for i,K in enumerate(books()):
        f = forward(SEG)[i]
        lab = np.array(g.sample(range(83),83))
        allowed = np.array(g.sample(range(83),30))
        rows = [lab[f[np.arange(T),allowed[list(r[:T])]]].tolist() for r in K[:9]]
        cert = solve(tensor(f,rows),30)
        verify(cert,locations(SEG)[i].tolist(),rows)
        assert cert['bound']>=9*T
    print('controls',monotonic()-start,flush=True)
    rows = [r[1:] for r in load().values()]
    data = []
    for order in ORDERS:
        for f,loc in zip(forward(order),locations(order)):
            cert = solve(tensor(f,rows),30)
            verify(cert,loc.tolist(),rows)
            data.append(cert)
            if len(data)%20==0 or len(data)<4:
                print(len(data),cert['bound'],cert['rounds'],monotonic()-start,flush=True)
    bounds = [x['bound'] for x in data]
    selected = {i:data[i] for i in (0,1,bounds.index(min(bounds)),bounds.index(max(bounds)))}
    result = dict(seconds=monotonic()-start,ceilings=bounds,selected=selected,
                  rounds=[x['rounds'] for x in data])
    (OUT/'exclusive.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    print(result['seconds'],bounds[:2],min(bounds),max(bounds),sum(v<845 for v in bounds))


if __name__=='__main__':
    main()
