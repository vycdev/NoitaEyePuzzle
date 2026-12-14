"""Exact M by per-panel occupancy and bond inclusion-exclusion."""
from collections import Counter
from functools import lru_cache
from itertools import permutations, product
from math import comb, factorial
import time
from trial import old, score, save


def convolve(a,b):
    h = Counter()
    for i,x in a.items():
        for j,y in b.items():
            h[i+j] += x*y
    return h


@lru_cache(None)
def terms(c, forced):
    # Compress c copies to m runs, scaling the EGF by c! per label.
    out = []
    for m in range(1,c+1):
        a = (-1)**(c-m)*comb(c-1,m-1)*factorial(c)//factorial(m)
        if not forced:
            out.append((m,0,a))
        out.append((m-1,1,a*m))
    return out


def extend(poly,c,forced=False):
    new = Counter()
    for (r,k),v in poly.items():
        for dr,dk,w in terms(c,forced):
            new[r+dr,k+dk] += v*w
    return new


@lru_cache(1200)
def loose(profile):
    if not profile:
        return {(0,0):1}
    return extend(loose(profile[:-1]),profile[-1])


@lru_cache(None)
def endpoint(profile,required):
    # Fixed endpoint letters, q=0,1,2. Other path positions can be
    # permuted freely. B[k] counts unordered k-prefix sets containing
    # required, with an ordered residual word.
    q = len(required)
    poly = loose(profile)
    for c in required:
        poly = extend(poly,c,True)
    B = Counter()
    for (r,k),v in poly.items():
        B[k] += factorial(r)*v
    den = 1
    for c in profile+required:
        den *= factorial(c)
    h = {}
    for k in range(max(q,1),len(profile)+q+1):
        z = factorial(k-q)*(B[k]-(k+1-q)*B[k+1])
        assert z>=0 and z%den==0
        if z:
            h[k] = z//den
    return h


@lru_cache(None)
def span(profile,boundary):
    # The two forbidden joins, when present in these panels, are distinct.
    h = Counter()
    for bits in product(range(2),repeat=len(boundary)):
        counts = list(profile)
        req = tuple(c for c,b in zip(boundary,bits) if b)
        for c in req:
            counts.remove(c)
        part = endpoint(tuple(counts),req)
        if len(req)%2:
            h.subtract(part)
        else:
            h.update(part)
    assert all(v>=0 for v in h.values())
    return +h


def allocations(values, lengths, joins):
    # Keep only total counts of each multiplicity per span and counts of
    # forbidden endpoints there. Split singleton labels last.
    single = {v for v in values if values[v]==1 and all(v not in j for j in joins)}
    labels = sorted(values.keys()-single,key=lambda v:-values[v])
    k = len(lengths)
    states = {(tuple(lengths), ((),)*k, ((),)*k):1}
    for v in labels:
        n = values[v]
        ways = [split for split in product(range(n+1),repeat=k) if sum(split)==n]
        nxt = Counter()
        for (space,profiles,bounds),weight in states.items():
            for split in ways:
                rem = tuple(a-b for a,b in zip(space,split))
                if min(rem)<0:
                    continue
                ps = tuple(tuple(sorted(p+(b,),reverse=True)) if b else p
                           for p,b in zip(profiles,split))
                bs = tuple(tuple(sorted(t+(b,))) if b and v in j else t
                           for t,b,j in zip(bounds,split,joins))
                nxt[rem,ps,bs] += weight
        states = nxt
    for (space,ps,bs),weight in states.items():
        assert sum(space)==len(single)
        mult = factorial(len(single))
        for a in space:
            mult //= factorial(a)
        final = tuple((p+(1,)*a,b) for p,b,a in zip(ps,bs,space))
        yield final,weight*mult


def panel(values,lengths,joins):
    assert all(len(j)==len(set(j)) for j in joins)
    h = Counter()
    count = 0
    for alloc,m in allocations(values,lengths,joins):
        count += 1
        g = {0:m}
        for p,b in alloc:
            g = convolve(g,span(p,b))
        h.update(g)
    return h,count


def brute():
    tested = 0
    for counts in [(1,), (2,), (2,1), (2,2),(4,2,1),(3,2,2,1)]:
        vals = [i for i,n in enumerate(counts) for _ in range(n)]
        words = set(permutations(vals))
        for a in range(1,len(vals)+1):
            lengths = [a,len(vals)-a] if a<len(vals) else [a]
            for j in ((),(0,),(1,),(0,1),(0,7)):
                joins = [j, (2,0)][:len(lengths)]
                h,_ = panel(Counter(vals),lengths,joins)
                ref = Counter()
                for s in words:
                    parts = [s[:a],s[a:]][:len(lengths)]
                    if all((not b or b[0]!=p[0]) and (len(b)<2 or b[1]!=p[-1])
                           and all(x!=y for x,y in zip(p,p[1:])) for p,b in zip(parts,joins)):
                        ref[sum(map(score,parts))] += 1
                assert h==ref,(counts,lengths,joins,h,ref)
                tested += 1
    return tested


def setup(x,runs,p):
    m = x[p]
    free = [(a,b) for i,a,b in runs if i==p]
    vals = Counter(y for a,b in free for y in m[a:b])
    lengths = [b-a for a,b in free]
    joins = [tuple([m[a-1]]+m[b:b+1]) for a,b in free]
    return vals,lengths,joins


if __name__ == '__main__':
    start = time.monotonic()
    tested = brute()
    print('tiny',tested,flush=True)
    x,_,runs = old.load()
    rows = []
    total = {0:1}
    for p in range(len(x)):
        vals,lengths,joins = setup(x,runs,p)
        h,n = panel(vals,lengths,joins)
        total = convolve(total,h)
        rows.append(dict(profiles=n,hist=sorted(h.items()),size=sum(h.values())))
        print(p,n,len(h),time.monotonic()-start,flush=True)
        loose.cache_clear()
    save('ordinary',dict(tiny=tested,rows=rows,hist=sorted(total.items()),seconds=time.monotonic()-start))
