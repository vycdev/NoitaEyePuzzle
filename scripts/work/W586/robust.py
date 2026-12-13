"""Disjoint contradictions, no token-to-rank selection."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
from time import perf_counter
import json
from list_test import OUT,MODES,ORDERS,NOUNS,lines,plant,rng,data
from replay import spell,raw


def edges(t,x):
    adj = [0]*len(t)
    for seq in (t,x):
        masks = defaultdict(int)
        for i,k in enumerate(seq):
            masks[k]|=1<<i
        for i,k in enumerate(seq):
            adj[i]^=masks[k]
    return adj


def bits(mask):
    while mask:
        h = mask&-mask
        yield h.bit_length()-1
        mask ^= h


def component(adj,m):
    queue = m&-m
    done = 0
    while queue:
        v = queue&-queue
        done |= v
        queue ^= v
        queue |= adj[v.bit_length()-1]&m&~done
    return done


def optimum(adj):
    # Enumerate unmatched or paired status for a minimum-degree vertex.
    # A leaf edge belongs to some maximum matching by endpoint exchange.
    @lru_cache(None)
    def visit(m):
        if not m:
            return ()
        group = component(adj,m)
        if group!=m:
            return visit(group)+visit(m^group)
        vs = list(bits(m))
        if len(vs)==1:
            return ()
        i = min(vs,key=lambda k:bin(adj[k]&m).count('1'))
        nbr = m&adj[i]
        if nbr==(m^(1<<i)):
            return tuple(zip(vs[::2],vs[1::2]))
        tail = m^(1<<i)
        best = ()
        for j in bits(nbr):
            r = ((i,j),)+visit(tail^(1<<j))
            if len(r)>len(best):
                best = r
            if len(best)==len(vs)//2 or not (nbr&(nbr-1)):
                return best
        return max(best,visit(tail),key=len)
    result = visit(sum(1<<i for i,row in enumerate(adj) if row))
    visit.cache_clear()
    return result


def brute(adj,vs):
    if not vs:
        return 0
    i,*tail = vs
    return max([brute(adj,tail)]+[1+brute(adj,[k for k in tail if k!=j]) for j in tail if adj[i]&(1<<j)])


def certificate(t,x,n):
    # Compute adjacency anew by pair tests. Delete a cut and count odd components.
    graph = {i:set() for i in range(len(t))}
    for i,j in combinations(graph,2):
        if (t[i]==t[j])!=(x[i]==x[j]):
            graph[i].add(j)
            graph[j].add(i)
    def components(vertices):
        remaining = set(vertices)
        while remaining:
            todo = {remaining.pop()}
            group = set(todo)
            while todo:
                more = graph[todo.pop()]&remaining
                remaining -= more
                todo.update(more)
                group.update(more)
            yield group
    barriers = []
    total = 0
    for group in components(graph):
        # Gallai-Edmonds: vertices that can be missed by an optimal
        # matching, then their external neighbors. Verify the bound
        # directly below, independently of how the barrier was found.
        ids = sorted(group)
        a = [sum(1<<k for k,j in enumerate(ids) if j in graph[i]) for i in ids]
        goal = len(optimum(a))
        if goal==len(ids)//2:
            cut = set()
        else:
            d = set()
            for k,v in enumerate(ids):
                y = [0 if i==k else row&~(1<<k) for i,row in enumerate(a)]
                if len(optimum(y))==goal:
                    d.add(v)
            cut = set().union(*(graph[v] for v in d))-d
        barriers.extend(cut)
        total += len(cut)+sum(len(c)//2 for c in components(group-cut))
    assert n==total
    return sorted(barriers)


def extract(packet,key,alternate=False):
    m,i,d,j,s = key
    parts = (spell if alternate else lines)(NOUNS,m,ORDERS[i])
    t = sum(parts,[]) if alternate else ''.join(parts)
    x = b''.join(packet[j+l][s:s+len(v)] for l,v in enumerate(parts if d else [t]))
    return t,x


def main():
    start = perf_counter()
    for i in range(160):
        g = rng('robust',i)
        n = 3+i%8
        a = [0]*n
        for j,k in combinations(range(n),2):
            if g.random()<.45 or i%8==0:
                a[j]|=1<<k
                a[k]|=1<<j
        r = optimum(a)
        assert len(r)==brute(a,list(range(n)))
    p,_ = data()
    q = raw()
    for i in range(24):
        x,y,key = plant(p,i)
        assert not optimum(edges(*extract(x,key)))
        assert optimum(edges(*extract(y,key)))
    stats = []
    for m in MODES:
        for d in (0,1):
            hist = Counter()
            low = 100
            exemplars = []
            n = len(''.join(lines(NOUNS,m,ORDERS[0])))
            for i in range(24):
                for j in range(6 if d else 9):
                    for s in range(1,14 if d else len(p[j])-n+1):
                        key = m,i,d,j,s
                        t,x = extract(p,key)
                        r = optimum(edges(t,x))
                        u,z = extract(q,key,True)
                        assert len({k for pair in r for k in pair})==2*len(r)
                        assert all((u[h]==u[k])!=(z[h]==z[k]) for h,k in r)
                        hist[len(r)]+=1
                        if len(r)<low:
                            low = len(r)
                            exemplars = []
                        if low==len(r):
                            exemplars.append((key,r))
            for key,r in exemplars:
                cut = certificate(*extract(q,key,True),low)
            key,r = exemplars[0]
            cut = certificate(*extract(q,key,True),low)
            stats.append(dict(mode=m,split=d,hist=hist,minimum=low,ties=len(exemplars),example=key,pairs=r,cut=cut))
            print(m,d,low,len(exemplars),flush=True)
    assert sum(sum(row['hist'].values()) for row in stats)==67200
    (OUT/'robust.json').write_text(json.dumps(dict(stats=stats,seconds=perf_counter()-start),indent=1)+'\n')

if __name__=='__main__':
    main()
