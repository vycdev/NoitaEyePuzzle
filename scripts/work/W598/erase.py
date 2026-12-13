"""Minimum number of lost bindings, using necessary local conflicts."""
import itertools
import json
import math
import sys
import time
from collections import defaultdict, deque
from pysat.card import CardEnc
from pysat.solvers import Solver
from circle import code, eyes, names, out, partitions, sizes, jump
from homophones import optimize


def conflicts(t,d,drop,links=False):
    n = len(t)
    graph = defaultdict(list)
    for i,a in enumerate(t):
        j = (i+d)%n
        if i not in drop and j not in drop:
            x,y = 2*a+1, 2*t[j]
            mask = (1<<i) if links else (1<<i)|(1<<j)
            graph[x].append((y,mask))
            graph[y].append((x,mask))
    # Every path asserts equality as long as all of its supporting sites remain.
    component = {}
    groups = defaultdict(list)
    for v in graph:
        if v not in component:
            component[v] = v
            stack = [v]
            while stack:
                for w,_ in graph[stack.pop()]:
                    if w not in component:
                        component[w] = v
                        stack.append(w)
    for a in sorted(set(t)):
        if 2*a in graph and 2*a+1 in graph:
            groups[component[2*a],component[2*a+1]].append(a)

    def paths(v,targets):
        support = {v:0}
        queue = deque([v])
        need = set(targets)
        while need:
            u = queue.popleft()
            for w,mask in graph[u]:
                if w not in support:
                    queue.append(w)
                    support[w] = support[u]|mask
                    need.discard(w)
        return support
    found = set()
    for block in groups.values():
        for k,a in enumerate(block[:-1]):
            rest = block[k+1:]
            left = paths(2*a,[2*b for b in rest])
            right = paths(2*a+1,[2*b+1 for b in rest])
            for b in rest:
                found.add(left[2*b]|right[2*b+1])
    return sorted(found,key=lambda x:(x.bit_count(),x))


def as_clause(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length()
        mask ^= low


def attempt(t,d,k,clauses,deadline):
    n = len(t)
    bound = CardEnc.atmost(lits=list(range(1,n+1)),bound=k)
    with Solver(name='cadical195',bootstrap_with=bound.clauses) as s:
        for mask in clauses:
            s.add_clause(list(as_clause(mask)))
        while s.solve():
            if time.perf_counter()>deadline:
                raise TimeoutError
            drop = {v-1 for v in s.get_model() if 1<=v<=n}
            new = conflicts(t,d,drop)
            if not new:
                return sorted(drop)
            for mask in new:
                s.add_clause(list(as_clause(mask)))
            clauses.extend(new)
    return None


def replay(t,d,k,clauses,drop):
    n = len(t)
    route = jump(n,d)
    def legal(kept):
        masked = [a if i in kept else max(t)+1+i for i,a in enumerate(t)]
        # Fresh signs must NOT be subject to distinctness. Filter them out.
        from circle import positions
        ends,_ = positions([(masked,route)])
        pairs = list(zip(ends[::2],ends[1::2]))
        m = len(set(t[i] for i in kept))
        return len(set(pairs[:m]))==m
    if drop is not None:
        assert len(drop)==k and legal(set(range(n))-set(drop))
    if k:
        # A fresh position graph on the support alone checks each conflict.
        # Sites appearing once outside that set impose no equalities.
        bound = CardEnc.atmost(lits=list(range(1,n+1)),bound=k-1,encoding=6)
        with Solver(name='g4',bootstrap_with=bound.clauses) as s:
            for mask in clauses:
                clause = list(as_clause(mask))
                s.add_clause(clause)
                graph,first = defaultdict(list),{}
                for v in clause:
                    i = v-1
                    j = first.setdefault(t[i],i)
                    for a,b in [(i,j),(route[i],route[j])]:
                        graph[a].append(b)
                        graph[b].append(a)
                label = {}
                for i in graph:
                    if i not in label:
                        queue = [i]
                        label[i] = i
                        for a in queue:
                            for b in graph[a]:
                                if b not in label:
                                    label[b] = i
                                    queue.append(b)
                assert len({(label[i],label[route[i]]) for i in first.values()})<len(first)
            assert not s.solve()
        return len(clauses)
    return 0


def tiny():
    total = 0
    for n in range(2,6):
        words = list(partitions(n))
        for t in words:
            for d in range(1,n):
                best = n
                for x in words:
                    p = code((x[i],x[(i+d)%n]) for i in range(n))
                    for erasures in range(best):
                        if any(code(t[i] for i in keep)==code(p[i] for i in keep)
                               for keep in itertools.combinations(range(n),n-erasures)):
                            best = erasures
                            break
                clauses = []
                for k in range(n):
                    drop = attempt(t,d,k,clauses,math.inf)
                    if drop is not None:
                        assert k==best
                        replay(t,d,k,clauses,drop)
                        break
                total += 1
    return total


def main():
    start = time.perf_counter()
    report = dict(tiny=tiny(),panels={})
    print('tiny',report['tiny'],flush=True)
    tables = []
    audit_seconds = 0
    for name,t in zip(names,eyes()):
        if name=='E3' and sys.argv[1:]==['--completed-only']:
            return
        n = len(t)
        h = math.lcm(*(math.gcd(n,m) for m in sizes if m!=n))
        groups = defaultdict(list)
        for d in range(1,n//2+1):
            if math.gcd(n,d)==1:
                groups[min(d%h,-d%h)].append(d)
        records,table = [],{}
        for key,ds in sorted(groups.items()):
            clauses = {d:[] for d in ds}
            for k in range(n):
                for d in ds:
                    drop = attempt(t,d,k,clauses[d],start+650+audit_seconds)
                    if drop is not None:
                        break
                if drop is not None:
                    break
            print(name,key,'cost',k,'d',d,'clauses',sum(map(len,clauses.values())),flush=True)
            stamp = time.perf_counter()
            cores = {}
            for r in ds:
                cores[r] = replay(t,r,k,clauses[r],drop if d==r else None)
                if time.perf_counter()-stamp+audit_seconds>650:
                    raise TimeoutError
            audit_seconds += time.perf_counter()-stamp
            records.append(dict(h=h,key=key,cost=k,d=d,erase=drop,verified_clauses=cores))
            table[d] = table[n-d] = (k,)
        tables.append(table)
        report['panels'][name] = records
        (out/'erase.json').write_text(json.dumps(report)+'\n')
        print('elapsed',time.perf_counter()-start,'audit',audit_seconds,flush=True)
    report['joint'] = optimize(tables,0)
    print(report['joint'])
    (out/'erase.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
