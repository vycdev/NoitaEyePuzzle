"""Sharp boundary for arbitrary full cycles, using frequency histograms only."""
from collections import Counter
import csv
import itertools
import json
import math
import time
from circle import eyes, names, out


def partitions(n,lo=1):
    if n==0:
        yield ()
    for i in range(lo,n+1):
        for suffix in partitions(n-i,i):
            yield (i,)+suffix


def theorem(hist):
    m = sum(hist.values())
    q = math.isqrt(m-1)+1
    lower = max(sum(n%2 for n in hist.values()),m-q*(q-1))
    upper = min(q,m-2*(q-1))
    return q,lower if lower<=upper else None


def replay(hist):
    # Independent DP. At each frequency choose some diagonal entries and
    # pair every other sign. First allocate a spanning path in the edge set.
    m = sum(hist.values())
    q = next(q for q in range(1,m+1) if q*q>=m)
    options = {0:([],[])}
    for f,n in sorted(hist.items()):
        options = {k+r:(loops+[f]*r,pairs+[f]*((n-r)//2))
                   for k,(loops,pairs) in options.items()
                   for r in range(n+1) if (n-r)%2==0 and k+r<=q}
    edges = sorted(itertools.combinations(range(q),2),key=lambda p:p[1]-p[0])
    for k in sorted(options):
        loops,pairs = options[k]
        if not q-1<=len(pairs)<=len(edges):
            continue
        adj = [[] for _ in range(q)]
        for i,f in enumerate(loops):
            adj[i].extend([i]*f)
        for (u,v),f in zip(edges,pairs):
            adj[u].extend([v]*f)
            adj[v].extend([u]*f)
        tour,stack = [],[0]
        while stack:
            a = stack[-1]
            if adj[a]:
                stack.append(adj[a].pop())
            else:
                tour.append(stack.pop())
        assert tour[0]==tour[-1] and set(tour)==set(range(q)) and not any(adj)
        assert Counter(Counter(zip(tour,tour[1:])).values())==hist
        return q,k
    return q,None


if __name__=='__main__':
    start = time.perf_counter()
    reports = dict(positive=0,unresolved=0,panels={})
    for n in range(1,17):
        for counts in partitions(n):
            hist = dict(enumerate(counts,1))
            q,k = theorem(hist)
            assert replay(hist)==(q,k)
            reports['positive' if k is not None else 'unresolved'] += 1
    alt = {}
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            if int(row['index'])>=2:
                alt.setdefault(row['message'],Counter())[row['value']] += 1
    for name,t,a in zip(names,eyes(),alt.values(),strict=True):
        hist = Counter(Counter(t).values())
        assert hist==Counter(a.values())
        q,k = theorem(hist)
        assert replay(hist)==(q,k)
        reports['panels'][name] = dict(hist=dict(hist),q=q,loops=k)
    print(reports,time.perf_counter()-start)
    (out/'counts.json').write_text(json.dumps(reports)+'\n')
