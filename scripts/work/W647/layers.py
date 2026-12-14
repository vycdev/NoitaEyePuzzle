"""Descriptive decomposition, M -> counts -> endpoints -> edges."""
from collections import Counter
from itertools import permutations
from statistics import mean
import time
from trial import inputs, old, score, rng, save
from ordinary import endpoint, span
from power647 import read


def laws(s,joins):
    vals = Counter(s)
    counts = tuple(sorted(vals.values(),reverse=True))
    a = span(counts,tuple(sorted(vals[j] for j in joins if j in vals)))
    required = tuple(vals.pop(v) for v in dict.fromkeys((s[0],s[-1])))
    b = endpoint(tuple(sorted(vals.values(),reverse=True)),required)
    if s[0]==s[-1]:
        b = {1:b[1]}
    assert score(s) in b and all(x<=a[k] for k,x in b.items())
    return a,b


def finite():
    n = 0
    for s in ((0,), (0,1,0), (0,1,2,0), (0,1,0,1,2,3,2,1)):
        words = {p for p in permutations(s) if all(x!=y for x,y in zip(p,p[1:]))}
        for j,k in ((3,4),(1,0),(2,1)):
            legal = {p for p in words if p[0]!=j and p[-1]!=k}
            ref = Counter(score(p) for p in legal)
            for x,y in set((p[0],p[-1]) for p in legal):
                z = [p for p in legal if (p[0],p[-1])==(x,y)]
                a,b = laws(z[0],(j,k))
                assert a==ref and b==Counter(score(p) for p in z)
                n += 1
    return n


def moments(d):
    n = sum(d.values())
    mu = sum(k*m for k,m in d.items())/n
    var = sum((k-mu)**2*(m/n) for k,m in d.items())
    return mu,var,int(len(d)==1)


def main():
    start = time.monotonic()
    tested = finite()
    obs,draw,runs = inputs()
    x,_,_ = old.load()
    exact = read('exact')
    result = dict(tiny=tested)
    for arm in ('eye','base','neg'):
        rows = []
        for i,graph in enumerate(exact[arm]):
            packet = obs if arm=='eye' else draw(rng(arm,i))
            local = []
            for s,r,(p,a,b) in zip(packet,graph,runs):
                joins = [x[p][a-1]]+x[p][b:b+1]
                assert len(set(joins))==len(joins)
                hs = [*laws(s,joins),dict(r['mass'])]
                local.append([moments(h) for h in hs])
            rows.append([list(map(sum,zip(*col))) for col in zip(*local)])
            if arm=='eye':
                result['local'] = local
        result[arm] = rows
    result['means'] = [list(map(mean,zip(*col))) for col in zip(*(result['base']+result['neg']))]
    result['seconds'] = time.monotonic()-start
    print(result['eye'],result['means'])
    save('layers',result)


if __name__ == '__main__':
    main()
