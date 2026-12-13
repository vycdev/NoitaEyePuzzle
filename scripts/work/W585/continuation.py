"""Exact conditional continuation probabilities for the selected E1 run."""
from collections import Counter
from functools import lru_cache
import itertools
from math import comb, factorial
import json
from time import monotonic
from trial import DIGITS, INV, GOOD, ABC, OUT, load
from extended import masks

cache = lru_cache(maxsize=None)


def items(h):
    return sum(i*m for i,m in enumerate(h))


def move(h,m,change):
    v = list(h)
    if m:
        v[m] += change
    return tuple(v)


def down(h,m):
    return move(move(h,m,-1),m-1,1)


@cache
def count(h,a,gap):
    n = items(h)
    if n==0:
        return 1
    if n==gap:
        a = 0
    return sum((h[m]-(a==m))*count(down(h,m),m-1,gap)
               for m in range(1,len(h)) if h[m]>(a==m))


@cache
def glued(h,a=0):
    # Glue selected consecutive occurrences of a repeated color into runs.
    if a:
        return glued(h)-glued(down(h,a),a-1)
    poly = [1]
    denom = 1
    for m in range(1,len(h)):
        for _ in range(h[m]):
            denom *= factorial(m)
            q = [0]*(len(poly)+m)
            for k in range(1,m+1):
                c = (-1)**(m-k)*comb(m-1,k-1)*factorial(m)//factorial(k)
                for j,u in enumerate(poly):
                    q[j+k] += u*c
            poly = q
    v = sum(x*factorial(j) for j,x in enumerate(poly))
    assert v%denom==0
    return v//denom


@cache
def allocate(h):
    # Group allocations to two strings by their two multiplicity profiles.
    empty = (0,)*len(h)
    sums = {(empty,empty):1}
    for m in range(1,len(h)):
        for _ in range(h[m]):
            nxt = Counter()
            for (u,v),n in sums.items():
                for x in range(m+1):
                    nxt[move(u,x,1),move(v,m-x,1)] += n
            sums = nxt
    return sums


def split(h,a,gap):
    if gap==0:
        return glued(h,a)
    total = 0
    for (u,v),n in allocate(move(h,a,-1)).items():
        y = gap-items(v)
        if 0<=y<=a:
            total += n*glued(move(u,a-y,1),a-y)*glued(move(v,y,1))
    return total


def profile(pool):
    c = Counter(pool)
    assert max(c,default=0)<=3
    return (0,c[1],c[2],c[3])


def check():
    n = 0
    for seq in ([0,0,1,1,2],[0,0,0,1,1,2,3],[0,1,2,3,4,5]):
        h = profile(Counter(seq).values())
        perms = set(itertools.permutations(seq))
        for prev in [-1,0,1,2]:
            a = seq.count(prev)
            for gap in range(len(seq)):
                actual = sum(x[0]!=prev and all(x[i]!=x[i-1] or i==len(x)-gap
                                                for i in range(1,len(x))) for x in perms)
                assert actual==count(h,a,gap)==split(h,a,gap)
                n += 1
    return n


def prefixes(row,free):
    stock = [0]*83
    for i in free:
        stock[row[i]] += 1
    h0 = profile(stock)
    symbols = [i for i,n in enumerate(stock) if n]
    # The entire matched leg gives carry 3 at 76, for any entering carry.
    for h in range(10):
        for t in range(51,76):
            d = DIGITS[t%6]
            c = row[t+1]
            p = (c-h-t)*INV[d]%83
            if t>=64:
                assert GOOD[p]
            h = (p*d+h+t)//83
        assert h==3
    by_wire = Counter()
    by_text = Counter()
    def wire(t,h,last,hist):
        if t==81:
            by_wire[hist,stock[last]] += 1
            return
        d = DIGITS[t%6]
        for x in symbols:
            if x!=last and stock[x]:
                p = (x-t-h)*INV[d]%83
                if GOOD[p]:
                    stock[x] -= 1
                    wire(t+1,(p*d+t+h)//83,x,down(hist,stock[x]+1))
                    stock[x] += 1

    def plain(t,h,last,hist):
        if t==81:
            by_text[hist,stock[last]] += 1
            return
        d = DIGITS[t%6]
        for p,char in enumerate(ABC):
            if char.isalpha() or char==' ':
                q,x = divmod(d*p+h+t,83)
                if x!=last and stock[x]:
                    old = stock[x]
                    stock[x] -= 1
                    plain(t+1,q,x,down(hist,old))
                    stock[x] = old

    wire(76,3,row[76],h0)
    plain(76,3,row[76],h0)
    assert by_wire==by_text
    gap = len(free)-21
    def verify(hist,a):
        v = count(hist,a,gap)
        assert v==split(hist,a,gap)
        return v
    denominator = verify(h0,stock[row[76]])
    numerator = sum(n*verify(hist,a) for (hist,a),n in by_wire.items())
    return dict(denominator=denominator,numerator=numerator,p=numerator/denominator,
                profiles=len(by_wire),prefixes=sum(by_wire.values()))


def main():
    start = monotonic()
    report = dict(tiny=check())
    data = load()
    row = data['E1']
    free = sorted(set(range(len(row)))-masks(data)[0])
    assert free==list(range(24,52))+list(range(77,98))
    assert not {row[23],row[52]}&{row[i] for i in free}
    report['trailing'] = prefixes(row,free[-21:])
    report['masked'] = prefixes(row,free)
    report['seconds'] = monotonic()-start
    print(report)
    (OUT/'continuation.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
