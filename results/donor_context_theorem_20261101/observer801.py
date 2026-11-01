"""Independent, pre-exposure brute-force literal observer. No historical imports.

Pairs are DISTINCT bodies i<j. Offset is q-p, so zero offset is excluded.
Maximal equal runs qualify before prefix trimming; intervals are half-open.
"""
from collections import defaultdict


def observe(bodies, L, s):
    assert L > 0 and s >= 0
    runs = []
    for i, a in enumerate(bodies):
        for j in range(i + 1, len(bodies)):
            b = bodies[j]
            for p in range(len(a)):
                for q in range(len(b)):
                    if p == q or a[p] != b[q]:
                        continue
                    if p and q and a[p-1] == b[q-1]:
                        continue
                    n = 0
                    while p+n < len(a) and q+n < len(b) and a[p+n] == b[q+n]:
                        n += 1
                    if n >= L+s:
                        runs.append((i,j,p,q,n))
    edges = set()
    intervals = []
    for i,j,p,q,n in runs:
        intervals.append((i,j,q-p,p+s,p+n))
        for t in range(s,n):
            edges.add(((i,p+t),(j,q+t)))
    return dict(runs=sorted(runs), edges=sorted(edges),
                intervals=sorted(intervals), **metrics(edges, intervals))


def metrics(edges, intervals):
    adjacency = defaultdict(set)
    for a,b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)
    seen = set()
    parts = []
    for root in sorted(adjacency):
        if root in seen:
            continue
        todo = [root]
        seen.add(root)
        part = []
        while todo:
            v = todo.pop()
            part.append(v)
            for w in adjacency[v] - seen:
                seen.add(w)
                todo.append(w)
        parts.append(sorted(part))
    groups = defaultdict(list)
    for i,j,d,a,b in intervals:
        if a < b:
            groups[i,j,d].append((a,b))
    merged = []
    for (i,j,d), spans in sorted(groups.items()):
        current = None
        for a,b in sorted(spans):
            if current is not None and a < current[1]:
                current = (current[0], max(b,current[1]))
            else:
                if current is not None:
                    merged.append((i,j,d,*current))
                current = (a,b)
        if current is not None:
            merged.append((i,j,d,*current))
    return dict(R=sum(map(len,parts)), J=len(parts), M=len(merged),
                largest=max(map(len,parts),default=0), parts=sorted(parts),
                merged=merged)


def no_clock_run(bodies, L=24):
    """Same-clock rule, strictly after first differing clock; no shifted use."""
    bad = []
    for i,a in enumerate(bodies):
        for j in range(i+1,len(bodies)):
            b = bodies[j]
            fork = next((t for t in range(min(len(a),len(b))) if a[t]!=b[t]),None)
            if fork is None:
                continue
            t = fork+1
            while t < min(len(a),len(b)):
                if a[t] != b[t]:
                    t += 1
                    continue
                begin = t
                while t < min(len(a),len(b)) and a[t] == b[t]:
                    t += 1
                if t-begin >= L:
                    bad.append((i,j,begin,t))
    return bad
