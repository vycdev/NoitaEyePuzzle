"""Directed path and endpoint matching controls."""
from collections import Counter
from functools import lru_cache
from itertools import permutations
import time
from screen import OUT, eyes, loss, rename, rng, holm, save
from replay import rebuild, parse


def verify(matrix,law):
    @lru_cache(None)
    def dp(i,remaining):
        if not remaining:
            return Counter({0:1})
        out = Counter()
        for j in remaining:
            if j==i or (law=='fixed' and j==8 and len(remaining)>1):
                continue
            for x,n in dp(i+1 if law=='match' else j,remaining-{j}).items():
                out[matrix[i][j]+x] += n
        return out
    return sum((dp(i,frozenset(range(9))-{i}) for i in
                (range(9) if law=='paths' else [0])),Counter())


def summary(hist,t,mc):
    size = sum(hist.values())
    return dict(counts=hist,n=size,mean=sum(x*v for x,v in hist.items())/size,
                tails=[(mc+sum(v for x,v in hist.items() if sign*x<=sign*t))/(mc+size)
                       for sign in [1,-1]])


def run():
    start = time.perf_counter()
    rows = eyes()
    original = rebuild()
    assert [s.encode() for s in rows]==original
    pairs = [(i,i+1) for i in range(8)]
    def score(a,b):
        return loss(a,b),len(set(a)&set(b))
    m = [[score(a[-32:],b[:32]) for b in rows] for a in rows]
    obs = [sum(m[i][j][k] for i,j in pairs) for k in range(2)]
    out = dict(matrix=m,observed=obs)
    tables = []
    for law in ['paths','fixed','match']:
        hist = [Counter(),Counter()]
        for path in permutations(range(9) if law=='paths' else range(1,8) if law=='fixed' else range(1,9)):
            if law=='match':
                if any(i==j for i,j in enumerate(path)):
                    continue
                edges = enumerate(path)
            else:
                if law=='fixed':
                    path = (0,)+path+(8,)
                edges = zip(path,path[1:])
            scores = [m[i][j] for i,j in edges]
            for k,v in enumerate(zip(*scores)):
                hist[k][sum(v)] += 1
        for k,h in enumerate(hist):
            assert h==verify([[v[k] for v in r] for r in m],law)
        out[law] = [summary(h,t,0) for h,t in zip(hist,obs)]
        tables.extend(out[law])
    g = rng('vocabulary')
    hist = [Counter(),Counter()]
    for _ in range(9999):
        r = rename(rows,g)
        total = [0,0]
        for i,j in pairs:
            a,b = r[i][-32:],r[j][:32]
            v,w = score(a,b)
            x,y = a.encode(),b.encode()
            assert v==parse(x)+parse(y)-parse(x+y)
            assert w==len(set(x))+len(set(y))-len(set(x+y))
            total[0] += v
            total[1] += w
        for h,x in zip(hist,total):
            h[x] += 1
    out['vocabulary'] = [summary(h,t,1) for h,t in zip(hist,obs)]
    tables.extend(out['vocabulary'])
    adj = holm([x for t in tables for x in t['tails']])
    print(obs)
    for i,table in enumerate(tables):
        table['holm'] = adj[i*2:i*2+2]
        print({k:v for k,v in table.items() if k!='counts'})
    save('neighbors',out,start)


if __name__=='__main__':
    run()
