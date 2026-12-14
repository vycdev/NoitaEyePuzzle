"""Enumerate only simple directed paths. Count all completions by minors."""
from collections import Counter, deque
from itertools import product
from math import factorial, prod
import time
from trial import inputs, rng, save, score, w, old


def shortest(adj, source, terminal):
    dist = {source:1}
    q = deque([source])
    while q:
        v = q.popleft()
        if v == terminal:
            return dist[v]
        for u in adj[v]:
            if u not in dist:
                dist[u] = 1+dist[v]
                q.append(u)
    raise AssertionError


def law(s):
    root, start = s[-1], s[0]
    adj = {v:Counter() for v in s}
    for v,u in zip(s,s[1:]):
        adj[v][u] += 1
    deg = {v:sum(row.values()) for v,row in adj.items()}
    # A vertex with only one exit has forced continuation. Trace it to a
    # branching vertex, or to the root. When a path visits a forced vertex
    # it also visits the end of the chain, so contraction preserves minors.
    branch = {x for x in adj if deg[x]>1 and x!=root}
    end = {}
    for x in adj:
        y = x
        while y not in branch and y!=root:
            y = next(iter(adj[y]))
        end[x] = y
    exits = {v:Counter(end[y] for y in adj[v].elements()) for v in branch}
    memo = {}
    def completions(rest):
        if rest in memo:
            return memo[rest]
        reduced = [[deg[x]*(x==y)-exits[x][y] for y in rest] for x in rest]
        memo[rest] = w.support.det(reduced)
        return memo[rest]

    paths = Counter()
    masses = Counter()
    prefix = [start]
    used = {start}
    def dfs(v, weight):
        if v == root:
            paths[len(prefix)] += 1
            rest = tuple(sorted(branch-used))
            masses[len(prefix)] += weight*completions(rest)
            return
        for u,k in adj[v].items():
            if u in used:
                continue
            used.add(u)
            prefix.append(u)
            dfs(u,weight*k)
            prefix.pop()
            used.remove(u)
    dfs(start,1)
    trees = sum(masses.values())
    assert min(masses)==shortest(adj,start,root)
    assert trees==completions(tuple(sorted(branch)))
    num = trees*prod(factorial(k-int(x!=root)) for x,k in deg.items())
    den = prod(factorial(k) for row in adj.values() for k in row.values())
    trails = num//den
    assert num%den==0 and trails==w.support.count(s)
    if trails<=2000:
        hist = Counter(score(t) for t in w.support.trails(s))
        assert sum(hist.values())==trails
        assert {k:m*trees for k,m in hist.items()}=={k:m*trails for k,m in masses.items()}
    return dict(trails=trails,paths=sum(paths.values()),by_size=sorted(paths.items()),
                trees=trees,mass=sorted(masses.items()),observed=score(s))


def small():
    graphs = {}
    for n in range(1,10):
        for s in product(range(3),repeat=n):
            if all(a!=b for a,b in zip(s,s[1:])):
                graphs[s[0],tuple(sorted(zip(s,s[1:])))] = s
    for s in graphs.values():
        law(s)
    return len(graphs)


if __name__ == '__main__':
    start = time.monotonic()
    checks = small()
    obs,draw,runs = inputs()
    data = dict(tiny=checks,runs=runs)
    for arm in ('eye','base','neg'):
        rows = []
        for i in range(1 if arm=='eye' else 24):
            packet = obs if arm=='eye' else draw(rng(arm,i))
            rows.append([law(s) for s in packet])
        data[arm] = rows
        print(arm,time.monotonic()-start,flush=True)
        data['seconds'] = time.monotonic()-start
        save('exact',data)
