"""Finite best possible detection using only the two measured counts."""
import itertools
from fractions import Fraction
import time
import numpy as np
from base import TMP, CELLS, dump, gen
from decide import get
from large_decide import large


def matrices(a,b):
    # No need to reject beyond the maximum control coordinates.
    shape = tuple(b.max(0)+1)
    def freq(x):
        h = np.zeros(shape,np.int64)
        keep = x[(x<shape).all(1)]
        np.add.at(h,tuple(keep.T),1)
        return h
    return freq(a),freq(b)


def dp(c,w,budget):
    """Row i: optimal through here given that the next height is at least j."""
    costs = c.cumsum(1)
    value = w.cumsum(1)
    prev = np.zeros((c.shape[1]+1,budget+1),np.int32)
    for cc,vv in zip(costs,value):
        new = np.full_like(prev,-1-int(w.sum()))
        new[0] = prev[0]
        for j,(k,y) in enumerate(zip(cc,vv),1):
            if k<=budget:
                new[j,k:] = prev[j,:budget+1-k]+y
        prev = np.maximum.accumulate(new[::-1],axis=0)[::-1]
    return int(prev[0,budget])


def transpose(c,w,budget):
    """Process R rows backwards. Keep every affordable prior upper bound on M."""
    old = np.zeros((budget+1,len(c)+1),np.int32)
    for j in reversed(range(c.shape[1])):
        current = np.zeros_like(old)
        for t in range(1,len(c)+1):
            current[:,t] = current[:,t-1]
            price = c[:t,j].sum()
            if price<=budget:
                val = old[:budget+1-price,t]+w[:t,j].sum()
                current[price:,t] = np.maximum(current[price:,t],val)
        old = current
    return int(old[-1,-1])


def fractional(c,w,budget):
    total = int(w[c==0].sum())
    pairs = sorted(((Fraction(int(v),int(k)),int(k)) for v,k in zip(w.flat,c.flat) if v and k),
                   reverse=True)
    for rate,k in pairs:
        total += rate*min(k,budget)
        budget -= min(k,budget)
        if not budget:
            break
    return int(total)


def tiny():
    g = gen('tiny ceiling')
    for _ in range(250):
        c,w = g.integers(6,size=(2,3,4))
        budget = int(g.integers(25))
        def evaluate(z,t):
            return sum(int(a[:j].sum()) for a,j in zip(z,t))
        choices = [t for t in itertools.product(range(5),repeat=3)
                   if t[0]>=t[1]>=t[2] and evaluate(c,t)<=budget]
        best = max(evaluate(w,t) for t in choices)
        assert best == dp(c,w,budget) == transpose(c,w,budget), (c,w,budget,best,dp(c,w,budget),transpose(c,w,budget))
        assert best <= fractional(c,w,budget)


if __name__ == '__main__':
    t = time.perf_counter()
    tiny()
    data = {}
    for trial,budget in [('main',99),('large',4999)]:
        other = np.load(TMP/('other.npz' if trial=='main' else 'more.npz'))
        for lang,m in CELLS:
            key = lang+str(m)
            cal = (get('cal',key) if trial=='main' else large(key,'cal'))[:,:2]
            nc = other['NC50'+lang]
            assert len(cal)==100*(budget+1)-1
            assert np.array_equal(nc[:,:3],nc[:,3:])
            row = []
            for j in range(3):
                c,w = matrices(cal,nc[:,j,:2])
                best = dp(c,w,budget)
                assert best == transpose(c,w,budget)
                any_rule = fractional(c,w,budget)
                assert best <= any_rule <= len(nc)
                row.append([best,any_rule])
            print(trial,key,row,flush=True)
            data[trial+key]=row
    dump('ceiling',dict(values=data,tiny=250,seconds=time.perf_counter()-t))
