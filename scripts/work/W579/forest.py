"""Graphic-rank cuts for copies exposed to a common transposition sequence."""
from itertools import combinations
import json
from time import monotonic
import networkx as nx
import numpy as np
from copies import atlas, obstruction, OUT, rng


def canonical(e):
    t,x,u,y = e
    return e if t<u else (u,y,t,x)


def cuts(edges,b=1):
    if not edges:
        return
    top = max(e[2] for e in edges)
    right = [[] for _ in range(top+1)]
    for e in sorted(edges):
        right[e[2]].append(e)
    for a in sorted(set(t for t,x,u,y in edges)):
        parent = list(range(83))
        tree = []
        for j in range(a+1,min(top,a+82//b)+1):
            for e in right[j]:
                t,x,u,y = e
                if t<a:
                    continue
                while x!=parent[x]:
                    x = parent[x]
                while y!=parent[y]:
                    y = parent[y]
                if x!=y:
                    tree.append(e)
                    parent[y] = x
            if len(tree)>b*(j-a):
                yield (a,j,len(tree)-b*(j-a),tree.copy())


def pack(edges,b):
    v = list(cuts(edges,b))
    dp = [(0,[])]
    for t in range(1,1+max(e[2] for e in edges)):
        dp.append(max([dp[-1]]+[(dp[a][0]+d,dp[a][1]+[z])
                  for z in v for a,j,d,_ in [z] if j==t],key=lambda x:x[0]))
    loss,blocks = dp[-1]
    seen = set()
    for a,j,d,tree in blocks:
        g = nx.Graph()
        for e in tree:
            t,x,u,y = e
            assert e in edges and a<=t<u<=j
            g.add_edge(x,y)
        assert not seen.intersection(tree)
        seen.update(tree)
        assert nx.is_forest(g) and len(g.edges)==len(tree)==b*(j-a)+d
        assert rank(edges,a,j)==len(tree)
    # Independent longest path with clock edges and forward jumps.
    G = nx.DiGraph()
    G.add_weighted_edges_from((i,i+1,0) for i in range(len(dp)-1))
    G.add_weighted_edges_from((a,j,d) for a,j,d,_ in v)
    assert nx.dag_longest_path_length(G)==loss
    return dict(loss=loss,violations=len(v),blocks=blocks)


def rank(edges,a,j):
    g = nx.Graph()
    g.add_edges_from((x,y) for t,x,u,y in edges if a<=t and u<=j)
    return g.number_of_nodes()-nx.number_connected_components(g)


def independent(edges,b=1):
    # Check every interval including those without a relation at its boundary.
    return {(a,j,v) for a in range(min(e[0] for e in edges),max(e[2] for e in edges))
            for j in range(a+1,max(e[2] for e in edges)+1)
            if (v:=rank(edges,a,j)-b*(j-a))>0}


def whole(groups):
    # Cover all subsets using minimal failed masks and duplicate-aware supersets.
    n = len(groups)
    masks = np.arange(2**n,dtype=np.int32)
    accepted = np.ones(2**n,bool)
    rejected = []
    calls = 0
    for m in range(1,2**n):
        if not accepted[m]:
            continue
        selected = [(i+1,g) for i,g in enumerate(groups) if m>>i&1]
        edges = {canonical(e) for i,g in selected for e in g}
        calls += 1
        z = next(cuts(edges),None)
        w = obstruction(selected)
        if z or w:
            if z:
                assert rank(edges,z[0],z[1])>z[1]-z[0]
            accepted[(masks&m)==m] = False
            rejected.append(m)
    # Verify exact mask accounting by downward/upward partition.
    hits = masks[accepted].tolist()
    best = max(map(int.bit_count,hits))
    largest = [[i+1 for i in range(n) if m>>i&1] for m in hits if m.bit_count()==best]
    for g in largest:
        assert not independent({canonical(e) for i in g for e in groups[i-1]})
    for m in rejected:
        assert not any((h&m)==m for h in hits)
    return dict(calls=calls,passed=len(hits),max_size=best,largest=largest,
                forbidden_masks=rejected)


def controls():
    r = rng('cuts',0)
    for i in range(24):
        b = i%3+1
        deck = list(range(15))
        rows = [deck.copy()]
        for t in range(10):
            for _ in range(b):
                a,c = r.sample(range(15),2)
                deck[a],deck[c] = deck[c],deck[a]
            rows.append(deck.copy())
        true = {(t,rows[t][x],u,rows[u][x]) for t,u in combinations(range(11),2)
                for x in range(15)}
        assert not list(cuts(true,b))
        bad = {(0,x,1,x+1) for x in range(b+1)}
        assert pack(bad,b)['loss']==1
        small = {(a,r.randrange(9),j,r.randrange(9)) for a,j in combinations(range(8),2)}
        assert {(a,j,d) for a,j,d,_ in cuts(small,b) if any(t==a for t,x,u,y in small)}==independent(small,b)


def main():
    start = monotonic()
    controls()
    groups = atlas()
    edges = {canonical(e) for g in groups for e in g}
    print('distinct',len(edges),flush=True)
    records = []
    for b in range(1,83):
        p = pack(edges,b)
        assert {(a,j,d) for a,j,d,_ in cuts(edges,b)}=={(a,j,d) for a,j,d in independent(edges,b)
                                                        if any(t==a for t,x,u,y in edges)}
        records.append(p)
        print(b,p['loss'],p['violations'],[(a,j,d) for a,j,d,_ in p['blocks']],flush=True)
        if not p['loss']:
            break
    masks = whole(groups)
    out = dict(seconds=monotonic()-start,relations=len(edges),bounds=records,masks=masks)
    (OUT/'forest.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['seconds'],masks['calls'],masks['passed'],masks['max_size'],masks['largest'][:10])


if __name__=='__main__':
    main()
