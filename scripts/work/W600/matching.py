"""Upper bounds for arbitrary monotone combinations of B coordinates."""
from collections import deque
import json
import math
import time
from pathlib import Path

OUT = Path('results/work/W600')


def edges(x,y,k):
    # First coordinate high, all other coordinates low. Intersect bitsets
    # of disruptions no worse than each intact candidate, coordinate by coordinate.
    adj = [(1<<len(y))-1]*len(x)
    for j in range(k):
        def order(v):
            return -v[j] if j==0 else v[j]
        idx = sorted(range(len(y)),key=lambda i:order(y[i]))
        t = mask = 0
        for i in sorted(range(len(x)),key=lambda i:order(x[i])):
            while t<len(idx) and order(y[idx[t]])<=order(x[i]):
                mask |= 1<<idx[t]
                t += 1
            adj[i] &= mask
    return adj


def match(adj):
    n = len(adj)
    left,right = [-1]*n,[-1]*n
    free = (1<<n)-1
    for root in sorted(range(n),key=lambda j:bin(adj[j]).count('1')):
        parent = {}
        q = deque([root])
        seen = 0
        while q:
            i = q.popleft()
            candidates = adj[i]&~seen
            end = candidates&free
            if end:
                v = (end&-end).bit_length()-1
                free ^= 1<<v
                while True:
                    right[v] = i
                    left[i],v = v,left[i]
                    if v<0:
                        break
                    i = parent[v]
                break
            seen |= candidates
            while candidates:
                h = candidates&-candidates
                candidates ^= h
                v = h.bit_length()-1
                parent[v] = i
                q.append(right[v])
    # Alternating paths from every unmatched left vertex.
    reach = {i for i,v in enumerate(left) if v<0}
    q = deque(reach)
    visited = 0
    while q:
        mask = adj[q.popleft()]&~visited
        visited |= mask
        while mask:
            h = mask&-mask
            mask ^= h
            u = right[h.bit_length()-1]
            assert u>=0
            if u not in reach:
                q.append(u)
                reach.add(u)
    return left,[i for i in range(n) if i not in reach],[j for j in range(n) if visited>>j&1]


def verify(x,y,k,links,a,b):
    # Direct comparisons, no bitsets. A cover and matching of equal size
    # prove optimality. Check uncovered rectangle contains no edge.
    def dominates(u,v):
        return v[0]>=u[0] and all(v[j]<=u[j] for j in range(1,k))
    pairs = [(i,j) for i,j in enumerate(links) if j>=0]
    assert len({j for i,j in pairs})==len(pairs)==len(a)+len(b)
    assert all(dominates(x[i],y[j]) for i,j in pairs)
    l = set(range(len(x)))-set(a)
    r = set(range(len(y)))-set(b)
    assert not any(dominates(x[i],y[j]) for i in l for j in r)
    return len(pairs)


def run(rows):
    n = len(rows)
    margin = math.sqrt(2*math.log(400)/n)
    result = []
    x = [v[0] for v in rows]
    for k in (2,5):
        for arm in (1,2):
            y = [v[arm] for v in rows]
            witness = match(edges(x,y,k))
            m = verify(x,y,k,*witness)
            upper = 1-m/n+margin
            print(k,arm,m,upper)
            result.append(dict(coords=k,arm=arm,size=m,upper=upper,witness=witness))
    return dict(n=n,margin=margin,results=result)


if __name__=='__main__':
    t = time.monotonic()
    rows = [r for k in range(8) for r,h in json.loads((OUT/('joint%d.json'%k)).read_text())]
    assert len(rows)==2048
    report = run(rows)
    report['seconds'] = time.monotonic()-t
    (OUT/'matching.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
