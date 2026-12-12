"""Necessary alphabet sizes from anonymous frequency budgets only."""
from collections import Counter
import itertools
import json
from math import ceil
import time
from test_screen import L, LANG, OUT, c, eye

T = sum(L)


def value(p,k):
    n = min(p,sum(max(2,min(5,(p*l+3*T-1)//(3*T))) for l in L))
    return 8*n-k*max(0,2*n-p)


def direct(p,k):
    seats = sum(2+sum(p*l>3*T*b for b in (2,3,4)) for l in L)
    return max(8*d-k*max(0,2*d-p) for d in range(min(seats,p)+1))


def bounds(k,s):
    vals = [value(p,k) for p in range(T+1)]
    assert vals==[direct(p,k) for p in range(T+1)]
    # At-most budget. Monotone values let unused occurrences be added anywhere.
    # Retain only cheapest P for each new score.
    items = [(p,v) for p,v in enumerate(vals) if p==0 or v>vals[p-1]]
    dp = [0]*(T+1)
    result = []
    for _ in range(32):
        dp = [max(dp[i-p]+v for p,v in items if p<=i) for i in range(T+1)]
        result.append(dp[T])
    # Verify by minimum cost for exact score, adding all useful prices by enumeration.
    costs = {0:0}
    assert max(vals)==vals[160]
    for v in result:
        nxt = {}
        for p in range(161):
            for old,cost in costs.items():
                if cost+p>T:
                    continue
                key = old+vals[p]
                if key not in nxt or nxt[key]>cost+p:
                    nxt[key] = cost+p
        assert max(nxt)==v
        costs = nxt
    return [(v+k*s)//8 for v in result]


def tiny():
    cases = tight = 0
    for freq in itertools.combinations_with_replacement(range(1,11),5):
        orig = [ceil(f/3) for f in freq]
        for perm in set(itertools.permutations(orig)):
            # Every eligible type promoted optimistically. For fewer signs,
            # 3d minus mandatory singletons cannot increase.
            used = [min(f,max(2,b)) for f,b in zip(freq,perm)]
            s = sum(max(0,2*d-f) for d,f in zip(used,freq))
            gap = 2*len(freq)+sum(freq)+s-3*sum(used)
            assert gap>=0
            tight += gap==0
            cases += 1
    return dict(cases=cases,tight=tight)


def controls(lang,arm):
    texts,par = c.parameters(lang)
    kept = 0
    worst = 10000
    for i in range(10000):
        r = c.rng(f'{lang}-20261203552-W552-pooled-{arm}',i)
        words,banks = c.design(r,texts[14:],arm,par)
        wires = [c.emit(r,w,b) for w,b in zip(words,banks)]
        if len(set(b''.join(wires)))!=83:
            continue
        if arm=='matched':
            for w,y in zip(words,wires):
                f = Counter(y)
                worst = min(worst,2*len(set(w))+len(y)+list(f.values()).count(1)-3*len(f))
        else:
            pooled = Counter(''.join(words))
            d = sum(len(set(y)) for y in wires)
            s = sum(list(Counter(y).values()).count(1) for y in wires)
            for k in range(5):
                worst = min(worst,sum(value(p,k) for p in pooled.values())+k*s-8*d)
        assert worst>=0
        kept += 1
        if kept==256:
            return dict(cases=kept,proposals=i+1,min_slack=worst)
    raise RuntimeError('control cap')


def main():
    before = time.perf_counter()
    out = {'tiny':tiny()}
    for lang in LANG:
        for arm in ('matched','packet'):
            out[lang+'-'+arm] = controls(lang,arm)
    wires = eye()
    d = [len(set(y)) for y in wires]
    s = [list(Counter(y).values()).count(1) for y in wires]
    out['matched'] = [(3*a-n-b+1)//2 for a,n,b in zip(d,L,s)]
    out['packet'] = [bounds(k,sum(s)) for k in range(5)]
    out['minimum'] = [next(i for i,v in enumerate(row,1) if v>=sum(d)) for row in out['packet']]
    out['seconds'] = time.perf_counter()-before
    print(out)
    (OUT/'pooled.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
