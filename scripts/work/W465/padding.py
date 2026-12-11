"""Earliest simultaneous embeddings preserving the crib equality pattern."""
import json
import random
from itertools import combinations
from functools import lru_cache
from screen import MENU, OUT, Q, source, menus
from replay import physical, NAMES, edges
from power import signature


def embed(s,x,y):
    # A greedy leftmost embedding dominates all later occurrences of the SAME label.
    n = len(s)
    if min(len(x),len(y))<n or x[0]!=y[0]:
        return None
    def suffix(t):
        result = [{} for _ in range(len(t)+1)]
        for i in reversed(range(len(t))):
            result[i] = result[i+1].copy()
            result[i][t[i]] = i
        return result
    fx,fy = suffix(x),suffix(y)
    L = [[0]*(len(y)+1) for _ in range(len(x)+1)]
    for i in reversed(range(len(x))):
        for j in reversed(range(len(y))):
            L[i][j] = L[i+1][j+1]+1 if x[i]==y[j] else max(L[i][j+1],L[i+1][j])
    last = {t:i for i,t in enumerate(s)}
    fresh = [len(set(s[k:])-set(s[:k])) for k in range(n)]
    best = max(len(x),len(y)) + 1
    answer = None
    seen = set()
    def search(i,j,k,taken,live,path):
        nonlocal best,answer
        if max(i,j)+n-k>=best or L[i][j]<n-k:
            return
        if k==n:
            best,answer = max(i,j),path
            return
        avail = fx[i].keys() & fy[j].keys()
        if len(avail-taken)<fresh[k] or not set(live.values())<=avail:
            return
        # A used label absent from either suffix can never be chosen again.
        state = (i,j,k,frozenset(taken & avail),tuple(sorted(live.items())))
        if state in seen:
            return
        seen.add(state)
        t = s[k]
        options = [live[t]] if t in live else avail-taken
        for a,b,v in sorted((fx[i][v],fy[j][v],v) for v in options):
            if a+n-k>=best:
                break
            nextlive = live.copy()
            if last[t]>k:
                nextlive[t] = v
            else:
                nextlive.pop(t,None)
            search(a+1,b+1,k+1,taken|{v},nextlive,path+[(a,b)])
    search(1,1,1,{x[0]}, {s[0]:x[0]} if last[s[0]] else {}, [(0,0)])
    if answer:
        u,v = zip(*answer)
        z = [x[i] for i in u]
        assert z==[y[i] for i in v] and edges(z)==edges(s)
        assert all(list(w)==sorted(set(w)) and w[0]==0 for w in (u,v))
        return dict(cost=best-n,path=answer)
    return None


def brute(s,x,y):
    def paths(z):
        for a in combinations(range(1,len(z)),len(s)-1):
            t = tuple(z[i] for i in (0,)+a)
            if edges(t)==edges(s):
                yield t,a[-1]+1-len(s)
    return min((max(i,j) for t,i in paths(x) for u,j in paths(y) if t==u),default=None)


def controls():
    rng = random.Random(46504)
    for _ in range(500):
        s = [rng.randrange(3) for _ in range(rng.randrange(2,6))]
        x,y = [[1]+[rng.randrange(4) for _ in range(rng.randrange(4,8))] for k in range(2)]
        r = embed(s,x,y)
        assert (r and r["cost"])==brute(s,x,y)
    for q,sp,a,d in MENU:
        s = source(Q[q],sp,d)
        x = list(signature(s))
        y = x.copy()
        x.insert(3,81)
        y.insert(5,82)
        y.insert(9,82)
        assert embed(s,x,y)["cost"]==2


def main():
    controls()
    b = physical()
    @lru_cache(None)
    def solve(s,a,k):
        return embed(s,b[NAMES[k]][a:],b[NAMES[k+1]][a:])
    rows = []
    for q,sp,a,d in MENU:
        s = signature(source(Q[q],sp,d))
        paths = [solve(s,a,k) for k in (0,2)]
        costs = [p and p["cost"] for p in paths]
        print(q+1,sp,a,d,costs,flush=True)
        rows.append(dict(paths=paths,cost=max(costs) if all(paths) else None))
    best = min((r["cost"] for r in rows if r["cost"] is not None),default=None)
    winners = {(signature(source(Q[q],sp,d)),a)
               for (q,sp,a,d),r in zip(MENU,rows) if best is not None and r["cost"]==best}
    ties = sum(any((signature(source(qs[q],sp,d)),a) in winners for q,sp,a,d in MENU)
               for qs in menus())
    print(best,ties)
    (OUT/"padding.json").write_text(json.dumps(dict(rows=rows,best=best,certified=ties),indent=1)+"\n")


if __name__=="__main__":
    main()
