"""Follow-up 8. Positive synthetic controls, arc consistency on original edges."""
from collections import defaultdict,deque
from functools import lru_cache
from itertools import product
from random import Random
from time import process_time, monotonic
import difference as D
import traces as T
from main import palette
from positive import packet


def solve(m,edges,end):
    full = (1<<m)-1
    adj = defaultdict(list)
    for (a,b),vals in edges.items():
        adj[b].append((a,vals))
        adj[a].append((b,D.bits(-x%m for x in D.members(vals))))
    initial = {u:full for u in adj}
    todo = set(adj)
    seeds = []
    while todo:
        root = min(todo,key=lambda u:(-len(adj[u]),u))
        seeds.append(root)
        initial[root] = 1
        stack = [root]
        while stack:
            a = stack.pop()
            if a in todo:
                todo.remove(a)
                stack.extend(b for b,_ in adj[a])
    splits = 0

    @lru_cache(maxsize=16384)
    def possible(source,arc):
        if not source or not arc:
            return 0
        if source.bit_count()+arc.bit_count()>m:
            return full
        out = 0
        for x in D.members(source):
            out |= (arc<<x|arc>>(m-x))&full
        return out

    def search(domains,changed):
        nonlocal splits
        q = deque(changed)
        pending = set(changed)
        while q:
            if process_time()>end:
                raise D.Cap
            a = q.popleft()
            pending.remove(a)
            for b,diff in adj[a]:
                reduced = domains[b]&possible(domains[a],diff)
                if not reduced:
                    return None
                if reduced!=domains[b]:
                    domains[b] = reduced
                    if b not in pending:
                        q.append(b)
                        pending.add(b)
        best = min(((dom.bit_count(),-len(adj[u]),u) for u,dom in domains.items()
                    if dom.bit_count()!=1),default=None)
        if best is None:
            return {u:dom.bit_length()-1 for u,dom in domains.items()}
        u = best[-1]
        def impact(x):
            return sum((domains[v]&possible(1<<x,rel)).bit_count() for v,rel in adj[u])
        for x in sorted(D.members(domains[u]),key=impact,reverse=True):
            if splits>=2_000_000:
                raise D.Cap
            splits += 1
            child = domains.copy()
            child[u] = 1<<x
            answer = search(child,[u])
            if answer is not None:
                return answer
        return None

    try:
        witness = search(initial,seeds)
        return ('SAT' if witness is not None else 'UNSAT'),splits,witness
    except D.Cap:
        return 'UNKNOWN',splits,None


def tiny():
    rng = Random(746)
    for i in range(400):
        m = i%5+2
        e = {(a,b):rng.randrange(1<<m) for a,b in product([0,1],[2,3]) if rng.random()<.85}
        answer = any(all(mask>>( (v[a]-v[b])%m ) & 1 for (a,b),mask in e.items())
                     for v in product(range(m),repeat=4))
        status,_,sol = solve(m,e,process_time()+1)
        assert status==('SAT' if answer else 'UNSAT')
        if sol is not None:
            D.verify(m,{k:set(D.members(mask)) for k,mask in e.items()},sol,None)


def main():
    start,wall = process_time(),monotonic()
    tiny()
    rng = Random(746)
    results = []
    for i in list(range(8))*2:
        conf = (list(T.STARTS)[i%3],(1,3)[i//4],i%2)
        lang,rule = T.CELLS[(i%4 + i//4)%4]
        col = palette(lang,rule)
        begin = process_time()
        wires = packet(rng,conf,lang,col)
        ev,back = T.trace(conf,wires)
        edges = T.constraints(ev,conf[1],col,'free')
        rev = T.reverse_constraints(back,conf[1],col,'free')
        m = 41 if (lang,rule)==('FI30','spread') else 82
        if m==41:
            assert all(v>>41==(v&((1<<41)-1)) for v in edges.values())
            edges = {e:v>>41 for e,v in edges.items()}
        status,splits,sol = solve(m,edges,begin+29)
        assert status!='UNSAT'
        if sol is not None:
            D.verify(82,rev,sol,None)
            T.replay(conf,wires,sol,col,'free')
        result = dict(setting='/'.join((T.label(conf),lang,rule)),status=status,
                      splits=splits,cpu=process_time()-begin)
        assert result['cpu']<30
        print(result,flush=True)
        results.append(result)
    T.save('vertex',dict(tiny=400,repeat=results[:8],fresh=results[8:],
                         cpu=process_time()-start,wall=monotonic()-wall))


if __name__=='__main__':
    main()
