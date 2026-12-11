"""Minimum aligned erasures by vertex cover, checked with maximal cliques."""
from functools import lru_cache
from itertools import combinations, product
import json
from screen import MENU, OUT, Q, source
from replay import physical, NAMES

MODES = ("paired", "forward", "inverse", "separate", "arbitrary")


def cover(n, forbidden):
    @lru_cache(None)
    def solve(edges):
        if not edges:
            return ()
        edge = min(edges, key=lambda e:(len(e),e))
        return min(((i,)+solve(frozenset(e for e in edges if i not in e)) for i in edge),
                   key=lambda a:(len(a),a))
    return sorted(solve(frozenset(forbidden)))


def compatible(s, cols, mode):
    # For arbitrary common symbols use E1's labels as their names.
    if mode == "arbitrary":
        s = cols[0]
    groups = [[x] for x in cols] if mode=="separate" else [cols[:2],cols[2:]]
    for group in groups:
        points = set().union(*(set(zip(s,c)) for c in group))
        if mode!="inverse" and len(points)!=len(set(x for x,y in points)):
            return False
        if mode!="forward" and len(points)!=len(set(y for x,y in points)):
            return False
    return True


def clique_size(s, cols, mode):
    def ok(indices):
        return compatible([s[i] for i in indices],[[c[i] for i in indices] for c in cols],mode)
    vertices = {i for i in range(len(s)) if ok([i])}
    adj = {i:{j for j in vertices if i!=j and ok([i,j])} for i in vertices}

    def bron(p,x):
        if not p:
            return 0 if not x else -100
        pivot = max(p|x,key=lambda i:len(p&adj[i]))
        best = -100
        for v in p-adj[pivot]:
            best = max(best,1+bron(p & adj[v], x & adj[v]))
            p.remove(v)
            x.add(v)
        return best
    return bron(vertices,set())


def distance(s, cols, mode):
    n = len(s)
    forbidden = []
    if mode not in ("separate","inverse"):
        forbidden.extend((i,) for i in range(n) if any(cols[k][i]!=cols[k+1][i] for k in (0,2)))
    for i,j in combinations(range(n),2):
        equal = [c[i]==c[j] for c in cols]
        if mode=="inverse":
            bad = s[i]!=s[j] and any({cols[k][i],cols[k+1][i]} & {cols[k][j],cols[k+1][j]}
                                      for k in (0,2))
        elif mode=="forward":
            bad = s[i]==s[j] and not all(equal)
        elif mode=="arbitrary":
            bad = len(set(equal))>1
        else:
            bad = any(b!=(s[i]==s[j]) for b in equal)
        if bad:
            forbidden.append((i,j))
    erase = cover(n,forbidden)
    keep = [i for i in range(n) if i not in erase]
    assert compatible([s[i] for i in keep],[[c[i] for i in keep] for c in cols],mode)
    assert clique_size(s,cols,mode) == len(keep)
    return erase


if __name__=="__main__":
    bodies = physical()
    rows = []
    for q,sp,a,d in MENU:
        s = source(Q[q],sp,d)
        cols = [bodies[k][a:a+len(s)] for k in NAMES]
        r = {mode:distance(s,cols,mode) for mode in MODES}
        print(q+1,sp,a,d,len(s),*[len(x) for x in r.values()])
        rows.append(dict(q=q+1, spaces=sp, start=a, digraph=d, n=len(s), erased=r))
    (OUT/"robust.json").write_text(json.dumps(rows,indent=1)+"\n")
