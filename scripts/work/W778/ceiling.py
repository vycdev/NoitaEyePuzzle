"""Finite ceiling on flags of any common monotone test with specified count budgets.

No target rejection decision comes from this optimization. Only dual upper bounds
are retained. The bound is valid for any nonnegative dual multipliers regardless
of solver accuracy, since missing reduced cost is charged at variable upper bounds.
"""
from collections import Counter
import itertools
import json
import time
import warnings

import numpy as np
from scipy import sparse
from scipy.optimize import linprog, OptimizeWarning

from common import OUT,TMP,X,READ,F,rng,grid,score,output

SCALE = 10**7


def corners(packet,frames):
    # Minimal list of points whose lower rectangles cover the packet.
    acc = []
    for f in (0,1):
        highest = -1
        for r,k in sorted([(int(r),int(k)) for (k,r),s in zip(packet,frames) if s==f],reverse=True):
            if k>highest:
                acc.append((f,k,r))
                highest = k
    return tuple(acc)


def direct_cost(cal,points):
    cost = []
    for f in (0,1):
        for v in cal[:,f]:
            use = np.zeros(len(v),bool)
            for s,k,r in points:
                if s==f:
                    use |= (v[:,0]<=k)&(v[:,1]<=r)
            cost.append(int(use.sum()))
    return cost


def matrix(cal,eye,packets,frames,budget):
    mandatory = corners(eye,frames)
    costs = direct_cost(cal,mandatory)
    assert max(costs)<=budget
    groups = Counter(corners(row,frames) for row in packets)
    nk,nr = np.maximum(eye.max(0),packets.max((0,1))).astype(int)+1
    hist = np.zeros((2,2,nk,nr),dtype=np.int64)
    for l,f in itertools.product(range(2),repeat=2):
        data = cal[l,f]
        a = data[(data[:,0]<nk)&(data[:,1]<nr)]
        np.add.at(hist[l,f],tuple(a.T),1)
    H = hist.cumsum(-2).cumsum(-1)
    def feasible(points):
        for f in (0,1):
            count = np.zeros(2,dtype=int)
            lo = -1
            for r,k in sorted(((r,k) for s,k,r in points if s==f),reverse=True):
                if k>lo:
                    count += H[:,f,k,r]
                    if lo>=0:
                        count -= H[:,f,lo,r]
                    lo = k
            if count.max()>budget:
                return False
        return True
    kept = {}
    for i,(p,w) in enumerate(groups.items()):
        ok = feasible(mandatory+p)
        if i%127==0:
            assert ok==(max(direct_cost(cal,mandatory+p))<=budget)
        if ok:
            kept[p]=w
    nslots = 2*nk*nr
    z = np.arange(nslots).reshape(2,nk,nr)
    ai,aj,av,b = [],[],[],[]
    def constraint(lhs,rhs):
        for j,v in lhs:
            ai.append(len(b))
            aj.append(j)
            av.append(v)
        b.append(rhs)
    for f in (0,1):
        for l in (0,1):
            constraint(((z[f,k,r],hist[l,f,k,r]) for k,r in zip(*np.nonzero(hist[l,f]))),budget)
        for k,r in itertools.product(range(nk),range(nr)):
            if k>0:
                constraint([(z[f,k,r],1),(z[f,k-1,r],-1)],0)
            if r>0:
                constraint([(z[f,k,r],1),(z[f,k,r-1],-1)],0)
    for p in mandatory:
        constraint([(z[p],-1)],-1)
    c = np.zeros(nslots+len(kept),np.int64)
    for i,(row,w) in enumerate(kept.items(),nslots):
        c[i]=w
        for p in row:
            constraint([(i,1),(z[p],-1)],0)
    A = sparse.csr_matrix((np.array(av,dtype=np.int64),(ai,aj)),shape=(len(b),len(c)))
    return A,np.array(b,dtype=np.int64),c,costs


def certificate(A,b,c,lam):
    # Python integers avoid any floating or fixed-width rounding in the certificate.
    assert len(lam)==len(b) and min(lam)>=0
    dual = sum(int(v)*int(w) for v,w in zip(lam,b))
    residual = [int(x)*SCALE for x in c]
    coo = A.tocoo()
    for i,j,v in zip(coo.row,coo.col,coo.data):
        residual[j] -= int(v)*int(lam[i])
    penalty = sum(max(0,x) for x in residual)
    return dict(rhs=dual,penalty=penalty,scale=SCALE,ceiling=(dual+penalty)//SCALE)


def optimize(cal,eye,packets,frames,budget):
    A,b,c,costs = matrix(cal,eye,packets,frames,budget)
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',category=OptimizeWarning,message='Unrecognized options detected.*')
        sol = linprog(-c,A_ub=A,b_ub=b,bounds=(0,1),method='highs',
                      options=dict(time_limit=300,threads=1))
    out = dict(n=len(packets),costs=costs,possible=int(c.sum()),shape=list(A.shape),status=sol.status)
    if not sol.success:
        return out
    lam = np.maximum(0,np.rint(-sol.ineqlin.marginals*SCALE).astype(np.int64))
    out.update(certificate(A,b,c,lam))
    out['dual'] = [[int(i),int(lam[i])] for i in np.flatnonzero(lam)]
    return out


def tiny():
    g = np.random.default_rng(778)
    options = [v for v in itertools.product(range(-1,3),repeat=3) if v[0]>=v[1]>=v[2]]
    frames = [0,0,1,1]
    eye = np.zeros((4,2),int)
    for _ in range(24):
        cal = g.integers(3,size=(2,2,12,2))
        controls = g.integers(3,size=(16,4,2))
        budget = max(4,max(direct_cost(cal,corners(eye,frames))))
        result = optimize(cal,eye,controls,frames,budget)
        def allowed(t,f):
            return t[0]>=0 and all(sum(k<=t[r] for k,r in v)<=budget for v in cal[:,f])
        feasible = [[v for v in options if allowed(v,f)] for f in (0,1)]
        opt = max(sum(all(k<=pair[f][r] for (k,r),f in zip(v,frames)) for v in controls)
                  for pair in itertools.product(*feasible))
        assert opt<=result['ceiling']<=result['possible']


def run():
    t0 = time.perf_counter()
    tiny()
    d = np.load(TMP/'envelope.npy',mmap_mode='r')
    cal = d[0,1,:,:2,10000:,:]
    ref = json.loads((OUT/'target.json').read_text())
    eye = np.array([ref['eyes'][n]['counts'] for n in READ])
    g = rng('envelope','n3')
    packets = {'N3':score(grid([X.n3_packet(g) for _ in range(500)])),
               'N1':np.load(TMP/'exact.npy')}
    res = {}
    for name,p in packets.items():
        a = optimize(cal,eye,p,F.tolist(),249)
        print(name,{k:v for k,v in a.items() if k!='dual'},flush=True)
        res[name] = a
    output('ceiling',dict(results=res,seconds=time.perf_counter()-t0))


if __name__ == '__main__':
    run()
