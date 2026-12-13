"""Upper certificate for simultaneous letter-bank and initial-label freedom."""
from itertools import permutations
import json
from time import monotonic
import warnings

import numpy as np
from scipy import sparse
from scipy.optimize import linprog, OptimizeWarning
from sun import ORDERS, T, OUT, SEG, load, locations, forward, books, rng

warnings.filterwarnings('ignore',category=OptimizeWarning,message='Unrecognized options.*threads.*')
UNIT = 10**6


def tensor(f,rows):
    n = f.shape[1]
    d = np.zeros((n,n,n),dtype=np.int32)
    for row in rows:
        np.add.at(d,(f[:len(row)],np.arange(n)[None,:],np.array(row)[:,None]),1)
    return d


def price(d,k,limit):
    n = d.shape[0]
    j,r,c = np.nonzero(d)
    m = len(c)
    aj,ia = np.unique(j*n+r,return_inverse=True)
    bc,ib = np.unique(r*n+c,return_inverse=True)
    na,nb = len(aj),len(bc)
    # Variables A, B, positive residuals, row, column, excess over threshold, threshold.
    offset = na+nb
    row = offset+m
    h = row+3*n
    costs = np.zeros(h+1)
    costs[row:h] = 1
    costs[h] = k
    z = np.arange(m)
    e = np.arange(n*n)
    v = np.arange(n)
    blocks = [(z,ia,-1),(z,na+ib,-1),(z,offset+z,-1),
              (m+n*j+c,offset+z,1),(m+e,row+e//n,-1),(m+e,row+n+e%n,-1),
              (m+n*n+aj%n,np.arange(na),1),(m+n*n+bc//n,na+np.arange(nb),1),
              (m+n*n+v,row+2*n+v,-1),(m+n*n+v,np.full(n,h),-1)]
    mat = sparse.coo_matrix((np.concatenate([np.full(len(x),s) for x,y,s in blocks]),
                             (np.concatenate([x for x,y,s in blocks]),
                              np.concatenate([y for x,y,s in blocks]))),
                             shape=(m+n*n+n,h+1)).tocsr()
    rhs = np.r_[-d[j,r,c],np.zeros(n*n+n)]
    ans = linprog(costs,mat,rhs,method='highs-ipm',options={'threads':1,'time_limit':limit})
    if ans.status==1:
        return None
    assert ans.success,ans.message
    z = np.maximum(0,(UNIT*ans.x).round().astype(np.int64))
    a,b = np.zeros((2,n*n),dtype=np.int64)
    a[aj] = z[:na]
    b[bc] = z[na:offset]
    a,b = a.reshape(n,n),b.reshape(n,n)
    u,v = z[row:row+n],z[row+n:row+2*n]
    w = np.maximum(0,UNIT*d.astype(np.int64)-a[:,:,None]-b[None,:,:]).sum(axis=1)
    u += np.maximum(0,(w-u[:,None]-v[None,:]).max(axis=1))
    value = int(u.sum()+v.sum()+np.sort(a.sum(axis=0)+b.sum(axis=1))[-k:].sum())
    assert abs(value/UNIT-ans.fun)<.5
    return dict(bound=value//UNIT,numerator=value,unit=UNIT,k=k,
        A=[[int(i),int(j),int(a[i,j])] for i,j in zip(*a.nonzero())],
        B=[[int(i),int(j),int(b[i,j])] for i,j in zip(*b.nonzero())],u=u.tolist(),v=v.tolist())


def verify(cert,loc,rows):
    # Independent tracking and Python integer arithmetic, with no numerical tolerance.
    n = len(loc[0])
    d = [[[0]*n for _ in range(n)] for _ in range(n)]
    for row in rows:
        for t,c in enumerate(row):
            for j,r in enumerate(loc[t]):
                d[j][c][r] += cert['unit']
    bank = [0]*n
    for j,r,q in cert['A']:
        assert q>=0
        bank[r] += q
        for c in range(n):
            d[j][c][r] -= q
    for r,c,q in cert['B']:
        assert q>=0
        bank[r] += q
        for j in range(n):
            d[j][c][r] -= q
    for j,u in enumerate(cert['u']):
        for c,v in enumerate(cert['v']):
            assert sum(max(0,z) for z in d[j][c])<=u+v
    value = sum(cert['u'])+sum(cert['v'])+sum(sorted(bank,reverse=True)[:cert['k']])
    assert value==cert['numerator'] and value//cert['unit']==cert['bound']


def control():
    g = rng('prices',0)
    for i in range(24):
        n = 4+i%4
        k = 1+i%(n-1)
        f = np.array([g.sample(range(n),n) for _ in range(9)])
        rows = [g.choices(range(n),k=9) for _ in range(3)]
        d = tensor(f,rows)
        exact = max(sum(sorted(d[range(n),:,p].sum(axis=0))[-k:]) for p in permutations(range(n)))
        cert = price(d,k,30)
        verify(cert,f.argsort(axis=1).tolist(),rows)
        assert exact<=cert['bound']
    for i,K in enumerate(books()):
        f = forward(SEG)[i]
        lab = np.array(g.sample(range(83),83))
        allowed = np.array(g.sample(range(83),30))
        rows = [lab[f[np.arange(T),allowed[list(r[:T])]]].tolist() for r in K[:9]]
        cert = price(tensor(f,rows),30,90)
        verify(cert,locations(SEG)[i].tolist(),rows)
        assert cert['bound']==9*T


def main():
    start = monotonic()
    control()
    print('controls',monotonic()-start,flush=True)
    rows = [r[1:] for r in load().values()]
    result = []
    for w in ORDERS:
        for f,loc in zip(forward(w),locations(w)):
            left = 900-(monotonic()-start)
            if left<=0:
                break
            cert = price(tensor(f,rows),30,left)
            if cert is None:
                break
            verify(cert,loc.tolist(),rows)
            if len(result)<2:
                (OUT/f'price{len(result)}.json').write_text(json.dumps(cert,separators=(',',':'))+'\n')
            result.append(cert['bound'])
            if len(result)%20==0 or len(result)<=2:
                print(len(result),min(result),max(result),monotonic()-start,flush=True)
        if monotonic()-start>=900:
            break
    (OUT/'prices.json').write_text(json.dumps(dict(seconds=monotonic()-start,
                                              bounds=result))+'\n')


if __name__=='__main__':
    main()
