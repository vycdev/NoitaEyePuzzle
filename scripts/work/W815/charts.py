"""Simultaneous chart completion, independent of the C++ cut search.

A template label may be shared by two as-yet-unlinked components. Such
identifications must be consistent across all panels. Treat them explicitly.
"""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, product
from data815 import L, w780_function

connect = w780_function('epochs.py','connect',L=L,defaultdict=defaultdict)
distance = w780_function('closure.py','distance')
forest = w780_function('closure.py','forest')
minimum = w780_function('local.py','minimum')
kernel = w780_function('audit.py','kernel')
tester = w780_function('local.py','tester',lru_cache=lru_cache,kernel=kernel,
                       minimum=minimum,combinations=combinations)


def materialize(rows, cuts):
    events, unequal = [], []
    for j,col in enumerate(zip(*rows)):
        nodes = [(i,int(0<=t<j),x) for i,(t,x) in enumerate(zip(cuts,col))]
        same = [v for i,v in enumerate(nodes) if j!=cuts[i]]
        events.append(same)
        if j in cuts:
            other = nodes[cuts.index(j)]
            events.append([other])
            unequal.append((same[0],other))
    comp = connect(events,1)
    assert comp == connect(events,2)
    if any(comp[u]==comp[v] for u,v in unequal):
        return 1, None
    ids = {x:i for i,x in enumerate(sorted(set(comp.values())))}
    charts = tuple({} for _ in range(8))
    for (r,seg,x),c in comp.items():
        if charts[2*r+seg].setdefault(ids[c],x)!=x:
            return 2, None
    for a,b in zip(charts[::2],charts[1::2]):
        f = {a[c]:b[c] for c in a.keys() & b.keys()}
        assert distance(f)==forest(f)
        if distance(f)>2:
            return 3, None
    diff = [(ids[comp[u]],ids[comp[v]]) for u,v in unequal]
    return 4, (charts,diff,len(ids))


def endpoints(a,b):
    # Alternating paths with TWO latent endpoints only. Direct each step
    # z -> pre[z] -> post^-1[pre[z]]. A path ending at a physical label
    # cannot be closed by identifying latent labels.
    inv = {x:z for z,x in b.items()}
    for z in a.keys()-b.keys():
        v=z
        while v in a and a[v] in inv:
            v=inv[a[v]]
        if v not in a:
            yield z,v


def complete(state, reverse=False):
    """Return one partition admitting all four exact distances, or None."""
    charts,diff,size = state
    seen = set()

    def rec(part):
        if part in seen:
            return
        seen.add(part)
        if any(part[u]==part[v] for u,v in diff):
            return
        changed = []
        for m in charts:
            d = {part[z]:x for z,x in m.items()}
            if len(d)!=len(m):
                return
            changed.append(d)
        bad = []
        for a,b in zip(changed[::2],changed[1::2]):
            cost = minimum(a.items(),b.items())
            if cost<=2:
                continue
            paths = list(endpoints(a,b))
            if len(paths) < cost-2:
                return
            bad.append(paths)
        if not bad:
            assert len(set(part))<=83
            return part
        # In a solution at least one pair of these endpoints must have
        # merged. Different even paths may first join and then close.
        paths = (max if reverse else min)(bad,key=len)
        choices = [(s,t) for s,t in paths]
        choices += [(s,t) for (s,_),(_,t) in product(paths,repeat=2) if (s,t) not in choices]
        for x,y in reversed(choices) if reverse else choices:
            a,b = sorted((x,y))
            result = rec(tuple(a if v==b else v for v in part))
            if result is not None:
                return result

    return rec(tuple(range(size)))


def permutation_pair(a,b,n=83):
    """Explicitly complete two partial bijections by closing alternating paths."""
    out = [dict(a),dict(b)]
    adj = defaultdict(list)
    for k,m in enumerate(out):
        for z,x in m.items():
            adj[z].append((n+x,k))
            adj[n+x].append((z,k))
    even = [[],[]]

    def edge(p,q,k):
        lo,hi = sorted((p,q))
        assert lo<n<=hi and lo not in out[k] and hi-n not in out[k].values()
        out[k][lo] = hi-n

    visited = set()
    for start in list(adj):
        if start in visited or len(adj[start])!=1:
            continue
        v,side = adj[start][0]
        visited.add(start)
        while len(adj[v])==2:
            v,side = next((w,k) for w,k in adj[v] if k!=side)
        visited.add(v)
        if (start<n)!=(v<n):
            edge(start,v,1-side)
        else:
            ends = [None,None]
            ends[1-side], ends[side] = v,start
            even[start>=n].append(ends)
    latent,physical = even
    free = [[i+k*n for i in range(n) if i+k*n not in adj] for k in (0,1)]
    while len(latent)<len(physical):
        latent.append([free[0].pop()]*2)
    while len(physical)<len(latent):
        physical.append([free[1].pop()]*2)
    for l,r in zip(latent,physical):
        for k in (0,1):
            edge(l[k],r[k],k)
    assert len(free[0])==len(free[1])
    for u,v in zip(*free):
        for k in (0,1):
            edge(u,v,k)
    for f in out:
        assert set(f)==set(f.values())==set(range(n))
    move = {x:out[1][z] for z,x in out[0].items()}
    assert distance(move)==forest(move)==minimum(a.items(),b.items())
    return out, distance(move)


def certificate(rows,cuts,state,part):
    charts,diff,size = state
    names = {v:i for i,v in enumerate(sorted(set(part)))}
    assert len(names)<=83 and all(part[u]!=part[v] for u,v in diff)
    chart = [{names[part[z]]:x for z,x in m.items()} for m in charts]
    assert list(map(len,chart))==list(map(len,charts))
    inv, swaps, mappings = [], [], []
    for a,b in zip(chart[::2],chart[1::2]):
        pair,cost = permutation_pair(a,b)
        assert cost<=2
        swaps.append(cost)
        inv.extend({x:z for z,x in m.items()} for m in pair)
        mappings.append([[m[j] for j in range(83)] for m in pair])
    for j,col in enumerate(zip(*rows)):
        common = {inv[i*2+int(0<=cuts[i]<j)][x] for i,x in enumerate(col) if cuts[i]!=j}
        assert len(common)==1
        if j in cuts:
            r = cuts.index(j)
            assert inv[r*2][col[r]] not in common
    return dict(costs=swaps,maps=mappings,merges=size-len(names))
