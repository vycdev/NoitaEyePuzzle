"""Audit whole-panel rejection cost by exact multiset word counts."""
from collections import Counter
from functools import lru_cache
from fractions import Fraction
from itertools import permutations
from math import comb, prod
from random import Random
import time

from screen import books, CELLS, generate, group, write
from selector import alt, streams, POLICIES


@lru_cache(None)
def acceptance(counts):
    # Glue selected consecutive occurrences of each color in their order.
    # f[j] = signed # ways to interleave compressed runs with j total blocks.
    f=[1]
    total=1
    n=0
    for m in counts:
        total*=comb(n+m,m)
        n+=m
        nxt=[0]*(n+1)
        for k in range(1,m+1):
            c=(-1)**(m-k)*comb(m-1,k-1)
            for j,u in enumerate(f):
                if u:
                    nxt[j+k]+=u*c*comb(j+k,k)
        f=nxt
    good=sum(f)
    assert 0<good<=total
    return good/total


def small_check():
    words=0
    for counts in [(3,2,2),(4,2,2),(2,2,1,1),(3,3,1),(1,1,1),(2,1)]:
        data=tuple(k for k,f in enumerate(counts) for _ in range(f))
        n=len(data)
        masses=set()
        orders=set(permutations(data))
        count=0
        for seq in orders:
            if any(x==y for x,y in zip(seq,seq[1:])):
                continue
            count+=1
            q=Fraction(1)
            for i,c in enumerate(seq):
                t=n-i-1
                q*=Fraction(seq[i:].count(c), t+1-(seq[i:].count(seq[i-1]) if i else 0))
                r=seq[i+1:].count(c)
                if t:
                    q*=Fraction((t-r)*(n-1),t*(n-1-r))
            masses.add(q)
        assert count/len(orders)==acceptance(counts) and len(masses)==1
        assert masses.pop()*count<=1
        words+=count
    return words


def main():
    t=time.perf_counter()
    words=small_check()
    texts=books()
    audit=[]
    for cell,seeds in zip(CELLS,streams()[0]):
        g=group(cell)
        cost={k:[] for k in POLICIES}
        fast={k:[] for k in POLICIES}
        for seed in seeds:
            paths=generate(Random(seed),texts[cell[0]],cell)[0]
            for k in POLICIES:
                w=paths if k=='uniform' else alt(paths,g,k)
                for row in w:
                    freq=tuple(sorted(Counter(row).values()))
                    p=acceptance(freq)
                    cost[k].append(p)
                    q=p/prod(1-j/(len(row)-1) for f in freq for j in range(1,f))
                    assert p<=q<=1.00000000001
                    fast[k].append(q)
        result={k:dict(fast_expect=999*sum(1/p for p in fast[k]),expect=999*sum(1/p for p in v),worst=1/min(v),
                       expected_over_cap=999*sum((1-p)**1000000 for p in v)) for k,v in cost.items()}
        print(cell,result,flush=True)
        audit.append(result)
    write('rejection.json',dict(exhaustive=words,arms=audit,seconds=time.perf_counter()-t))


if __name__=='__main__':
    main()
