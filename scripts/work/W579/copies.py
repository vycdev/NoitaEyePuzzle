"""Necessary copy constraints for the 18 atlas pairs. No chart output."""
from collections import defaultdict, Counter
from itertools import combinations
import json
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver
from sun import SEG, ORDERS, T, OUT, load, locations, forward, rng

ATLAS = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')


def signature(row):
    d = {}
    return [d.setdefault(x,len(d)) for x in row]


def atlas():
    v = load()
    result = []
    for r in json.loads(ATLAS.read_text())['rows']:
        a,b = r['bodies']
        (s,e),(t,u) = r['coordinates']
        x,y = v[a][s:e],v[b][t:u]
        assert signature(x)==signature(y)==r['core_signature']
        assert sorted(set(zip(x,y)))==list(map(tuple,r['forward_map']))
        result.append([(s-1+i,c,t-1+i,d) for i,(c,d) in enumerate(zip(x,y))])
    assert len(result)==18
    return result


def components(edges,loc,f,k):
    graph = defaultdict(list)
    for t,x,u,y in edges:
        graph[x].append((t,u,y))
        graph[y].append((u,t,x))
    todo = set(graph)
    sets = []
    while todo:
        root = min(todo)
        opts = set()
        for start in range(83):
            site = {root:start}
            queue = [root]
            good = True
            for x in queue:
                for t,u,y in graph[x]:
                    r = loc[t][site[x]]
                    z = f[u][r]
                    if r>=k or (y in site and site[y]!=z) or (y not in site and z in site.values()):
                        good = False
                        break
                    if y not in site:
                        site[y] = z
                        queue.append(y)
                if not good:
                    break
            if good:
                todo.difference_update(site)
                opts.add(sum(1<<j for j in site.values()))
        if not opts:
            return False
        sets.append(sorted(opts))
    def pack(remaining):
        if not remaining:
            return True
        x,*tail = sorted(remaining,key=len)
        return any(pack([[b for b in other if not b&a] for other in tail]) for a in x)
    return pack(sets)


def boolean(edges,f,k):
    # For each edge, enumerate permitted pairs of start slots by plaintext rank.
    dom = {}
    pairs = []
    for t,x,u,y in edges:
        p = [(a,b) for a,b in zip(f[t][:k],f[u][:k]) if (x==y)==(a==b)]
        for label,allowed in ((x,{a for a,b in p}),(y,{b for a,b in p})):
            if label in dom:
                dom[label] &= allowed
            else:
                dom[label] = allowed
            if not dom[label]:
                return False
        pairs.append((x,y,p))
    # Exact support filtering. Remaining choices checked by Boolean satisfiability.
    changed = True
    while changed:
        changed = False
        for x,y,p in pairs:
            s = [(a,b) for a,b in p if a in dom[x] and b in dom[y]]
            if not s:
                return False
            if len(s)<len(dom[x]) or len(s)<len(dom[y]):
                dom[x],dom[y] = {a for a,b in s},{b for a,b in s}
                changed = True
    def var(x,a):
        return 1+83*x+a
    with Solver(name='g3') as solver:
        used = defaultdict(list)
        for x,d in dom.items():
            vs = [var(x,a) for a in d]
            solver.add_clause(vs)
            for a in d:
                used[a].append(var(x,a))
            for i,j in combinations(vs,2):
                solver.add_clause([-i,-j])
        for vs in used.values():
            for i,j in combinations(vs,2):
                solver.add_clause([-i,-j])
        for x,y,p in pairs:
            for a,b in p:
                if a in dom[x]:
                    solver.add_clause([-var(x,a),var(y,b)])
        return solver.solve()


def obstruction(groups):
    # Edges are oriented from earlier to later. Gap one with unequal names forces a swap.
    moves = {}
    def orient(e):
        t,x,u,y = e
        return e if t<u else (u,y,t,x)
    edges = [(i,*orient(e)) for i,g in groups for e in g]
    for i,t,x,u,y in edges:
        if u==t+1 and x!=y and t not in moves:
            moves[t] = (i,x,y)
    for i,t,x,u,y in edges:
        if all(j in moves for j in range(t,u)):
            z = x
            for j in range(t,u):
                _,a,b = moves[j]
                z = b if z==a else a if z==b else z
            if z!=y:
                back = y
                for j in reversed(range(t,u)):
                    _,a,b = moves[j]
                    back = {a:b,b:a}.get(back,back)
                assert back!=x
                return dict(edge=[i,t,x,u,y],steps=[moves[j] for j in range(t,u)],got=z,back=back)


def verify():
    for i in range(24):
        r = rng('copies',i)
        o = ORDERS[5*i]
        loc,f = locations(o)[i%2].tolist(),forward(o)[i%2].tolist()
        lab = r.sample(range(83),83)
        legs = []
        for d in (1,2,7):
            legs.append([(t,lab[f[t][x]],t+d,lab[f[t+d][x]]) for t,x in
                         enumerate(r.choices(range(30),k=30),55)])
        assert not obstruction(list(enumerate(legs)))
        positive = sum(legs,[])
        broken = positive+[(*positive[0][:3],(positive[0][3]+1)%83)]
        for edges,ok in ((positive,True),(broken,False)):
            assert components(edges,loc,f,30)==boolean(edges,f,30)==ok
        bad = [(1,[(5,0,6,1),(6,2,7,3)]),(2,[(5,0,7,3)])]
        assert obstruction(bad)


def main():
    start = monotonic()
    verify()
    A = atlas()
    rows = []
    for w in ORDERS:
        for loc,f in zip(locations(w).tolist(),forward(w).tolist()):
            mismatch = [sum(loc[t][x]!=loc[u][y] for t,x,u,y in group) for group in A]
            record = [mismatch]
            for k in (83,30):
                ok = []
                for i,group in enumerate(A,1):
                    q = components(group,loc,f,k)
                    assert q==boolean(group,f,k)
                    if q:
                        ok.append(i)
                record.append(ok)
            rows.append(record)
    ids = list(enumerate(A,1))
    fails = [w for p in combinations(ids,2) if (w:=obstruction(p))]
    out = dict(seconds=monotonic()-start,scan=rows,conflicts=fails,all=obstruction(ids))
    (OUT/'copies.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['seconds'],rows[:2],len(fails),out['all'])
    print('minimum',list(map(min,zip(*(r[0] for r in rows)))))
    for j in (1,2):
        print(Counter(x for r in rows for x in r[j]))


if __name__=='__main__':
    main()
