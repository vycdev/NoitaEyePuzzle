"""Recompute the sign law by binomial inversions on vertex deletions."""
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby
from math import comb, factorial, prod

from moments import ARMS, parameters, pools, rng_for, generate
from profile_law import joint, STRIDE
from screen import L, LANG, save
from law import counts


@lru_cache(None)
def path(n,cap):
    # For j deleted vertices, distribute n-j survivors in j+1 gaps, c nonempty.
    return {(j,c):comb(j+1,c)*comb(n-j-1,c-1)
            for j in range(min(n-1,cap)+1) for c in range(1,min(n-j,j+1)+1)} | (
                {(n,0):1} if n<=cap else {})


@lru_cache(None)
def invert(k,runs):
    n = sum(runs)
    h = {(0,0):1}
    for size in runs:
        nxt = Counter()
        for (i,u),a in h.items():
            for (j,v),b in path(size,k).items():
                if i+j<=k:
                    nxt[i+j,u+v] += a*b
        h = nxt
    # In a q-colour palette count all assignments with j marked singleton colours.
    marked = Counter()
    for (j,c),a in h.items():
        for q in range(j,k+1):
            marked[q,j] += a*factorial(j)*comb(q,j)*(q-j)**c*(q-j-1)**(n-j-c)
    # First exclude absent colours; then invert C(actual_singletons,j).
    out = {}
    for d in range(1,k+1):
        onto = [sum((-1)**(d-q)*comb(d,q)*marked[q,j] for q in range(j,d+1))
                for j in range(d+1)]
        for s in range(d+1):
            ways = comb(k,d)*sum((-1)**(j-s)*comb(j,s)*onto[j] for j in range(s,d+1))
            assert ways>=0
            if ways:
                out[d,s] = ways
    assert out==counts(k,runs)
    return out


def packed(w,bank):
    runs = defaultdict(list)
    for c,group in groupby(w):
        runs[c].append(len(list(group)))
    laws = [invert(bank[c],tuple(sorted(lengths))) for c,lengths in runs.items()]
    total = prod(sum(t.values()) for t in laws)
    # Carry-free base for S. Multiply the polynomials in D separately.
    width = total.bit_length()
    acc = {0:1}
    for t in laws:
        poly = Counter()
        for (d,s),ways in t.items():
            poly[d] += ways << (width*s)
        nxt = defaultdict(int)
        for i,x in acc.items():
            for j,y in poly.items():
                nxt[i+j] += x*y
        acc = nxt
    law = {}
    mask = (1<<width)-1
    for d,v in acc.items():
        s = 0
        while v:
            if v&mask:
                law[d*STRIDE+s] = v&mask
            s += 1
            v >>= width
    assert sum(law.values())==total
    return law


def main():
    start = time.perf_counter()
    tested = 0
    for n in L:
        w = 'A'*n
        assert packed(w,{'A':83})==joint(w,{'A':83})
        tested += 1
    for lang in LANG:
        texts,par = parameters(lang)
        for i in range(128):
            words = generate(rng_for(lang+'-profile-train',i),texts[:16])
            for arm in ARMS:
                for w in words:
                    b = pools(w,arm,par)
                    assert packed(w,b)==joint(w,b)
                    tested += 1
        print(lang,tested,invert.cache_info(),flush=True)
    save('inversion',dict(tested=tested,components=invert.cache_info().misses,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
