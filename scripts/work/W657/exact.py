"""Exact M by allocating each distinct symbol, then ordering the runs."""
from collections import Counter
from functools import lru_cache
from itertools import product
from math import comb, factorial, prod, sqrt
from time import monotonic
import json
from screen657 import OUT, Test


@lru_cache(None)
def parts(n,k):
    if k==1:
        return [(n,)]
    return [(i,)+t for i in range(n+1) for t in parts(n-i,k-1)]


def multinomial(ns):
    return factorial(sum(ns))//prod(map(factorial,ns))


@lru_cache(None)
def orders(profile):
    # Glue i-1 of the two or three copies' internal gaps, with alternating signs.
    # For each number k of surviving blocks, insert the new color's blocks
    # among all previous blocks, ignoring any restrictions on their neighbors.
    coeff = [1]
    for m, freq in enumerate(profile,1):
        for _ in range(freq):
            nxt = [0]*(len(coeff)+m)
            for k in range(1,m+1):
                c = (-1)**(m-k)*comb(m-1,k-1)
                for i,v in enumerate(coeff):
                    nxt[i+k] += v*c*comb(i+k,k)
            coeff = nxt
    return sum(coeff)


def reduce_one(profile,m):
    counts = list(profile)
    counts[m-1] -= 1
    assert counts[m-1]>=0
    if m>1:
        counts[m-2] += 1
    return tuple(counts)


@lru_cache(None)
def legal(profile,l,r):
    # Distinct fixed seam symbols. Forcing a wrong first/last cell leaves
    # a shorter run with that same forbidden neighbor on the reduced side.
    v = orders(profile)
    if l:
        v -= legal(reduce_one(profile,l),l-1,0)
    if r:
        v -= legal(reduce_one(profile,r),0,r-1)
    if l and r:
        v += legal(reduce_one(reduce_one(profile,l),r),l-1,r-1)
    assert v>=0
    return v


def distribution(pool,widths,seams):
    # One row per span: numbers of singles, doubles, triples and
    # local multiplicities of its two forbidden boundary labels.
    assert max(pool.values())<=3 and all(l!=r for l,r in seams)
    k = len(widths)
    special = set(v for pair in seams for v in pair)
    single = sum(m==1 and v not in special for v,m in pool.items())
    items = sorted(((m,v) for v,m in pool.items() if m>1 or v in special),reverse=True)
    states = {((0,0,0,0,0)*k,0):1}
    for m,v in items:
        nxt = Counter()
        changes = []
        for alloc in parts(m,k):
            delta = []
            for n,(l,r) in zip(alloc,seams):
                delta.extend((int(n==1),int(n==2),int(n==3),n*(l==v),n*(r==v)))
            changes.append((alloc,delta,int(alloc[0]*alloc[-1]>0)))
        for (s,h),weight in states.items():
            room = [w-s[j]-2*s[j+1]-3*s[j+2] for j,w in zip(range(0,len(s),5),widths)]
            for alloc,delta,gain in changes:
                if all(n<=z for n,z in zip(alloc,room)):
                    nxt[tuple(a+b for a,b in zip(s,delta)),h+gain] += weight
        states = nxt
    out = Counter()
    unrestricted = 0
    for (s,h),weight in states.items():
        fill = [w-s[j]-2*s[j+1]-3*s[j+2] for j,w in zip(range(0,len(s),5),widths)]
        assert sum(fill)==single
        ways = loose = weight*multinomial(fill)
        sizes = []
        for j,n,w in zip(range(0,len(s),5),fill,widths):
            a,b,c,l,r = s[j:j+5]
            sizes.append(a+b+c+n)
            ways *= legal((a+n,b,c),l,r)
            loose *= factorial(w)//(2**b*6**c)
        unrestricted += loose
        if ways:
            out[h,sizes[0],sizes[-1]] += ways
    assert unrestricted==multinomial(pool.values())
    return out,unrestricted


def convolve(dists):
    total = {0:1}
    for hist in dists:
        nxt = Counter()
        for i,a in total.items():
            for j,b in hist.items():
                nxt[i+j] += a*b
        total = nxt
    return total


def summary(hist,v):
    n = sum(hist.values())
    mu = sum(i*w for i,w in hist.items())/n
    return dict(observed=v,support=[min(hist),max(hist),len(hist)],mean=mu,
                sd=sqrt(sum(i*i*w for i,w in hist.items())/n-mu**2),
                ties=hist.get(v,0)/n,upper=sum(w for i,w in hist.items() if i>=v)/n,
                lower=sum(w for i,w in hist.items() if i<=v)/n)


def main():
    start = monotonic()
    report = json.loads((OUT/'screen.json').read_text())
    for case in report['tiny']:
        d,_ = distribution(Counter(map(int,case['pool'])),[5,5],[(0,1),(1,2)])
        tally = Counter()
        for (h,a,b),n in d.items():
            tally[str(h*h)] += n
        assert tally==case['hist']
    test = Test()
    out = {}
    all_hists, conditional, scores = {},{},{}
    for p in test.active:
        x = test.body[p]
        pool = Counter(x[i] for i in test.free[p])
        runs = test.runs[p]
        widths = [b-a for a,b in runs]
        seams = [(x[a-1],x[b] if b<len(x) else None) for a,b in runs]
        assert [i for i,w in enumerate(widths) if w>=5]==[0,len(widths)-1]
        left,right = [set(x[a:b]) for a,b in runs if b-a>=5]
        v = len(left&right)**2
        scores[p] = v
        assert v==report['eyes']['terms'][p]
        joint,unrestricted = distribution(pool,widths,seams)
        hist,cond = Counter(),Counter()
        for (h,a,b),n in joint.items():
            hist[h*h] += n
            if (a,b)==(len(left),len(right)):
                cond[h*h] += n
        assert hist[v] and cond[v]
        all_hists[p],conditional[p] = hist,cond
        out[p] = dict(pool=len(pool),widths=widths,seams=seams,legal=sum(hist.values()),
                      unrestricted=unrestricted,accept=sum(hist.values())/unrestricted,
                      full=summary(hist,v),fixed=summary(cond,v),hist=hist,conditioned=cond,
                      joint=sorted([*key,n] for key,n in joint.items()))
        print(p,out[p]['full'],out[p]['fixed'],flush=True)
    target = sum(scores.values())
    full = convolve(all_hists.values())
    fixed = convolve(conditional.values())
    out['total'] = dict(full=summary(full,target),fixed=summary(fixed,target),
                        fixed_hist=fixed,den=sum(full.values()),
                        numerator=sum(n for i,n in full.items() if i>=target))
    out['drop'] = {p:summary(convolve(h for q,h in all_hists.items() if p!=q),target-v)
                   for p,v in scores.items()}
    out['seconds'] = monotonic()-start
    print(out['total']['full'],out['total']['fixed'],out['seconds'])
    (OUT/'exact.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
