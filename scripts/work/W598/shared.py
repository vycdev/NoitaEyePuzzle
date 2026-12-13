"""Universal endpoint equalities by propagation and independent two-color SAT."""
import itertools
import json
import math
import time
from collections import Counter
from pysat.solvers import Solver
from circle import code, eyes, out, partitions, endpoints, jump


def closure(labels, edges):
    p = list(range(max(labels)+1))
    def root(i):
        while i!=p[i]:
            p[i] = p[p[i]]
            i = p[i]
        return i
    for u,v in edges:
        p[root(labels[u])] = root(labels[v])
    return code(root(i) for i in labels)


def solve(tapes,unit=False,common=False,limit=300):
    start = time.perf_counter()
    count = 2*(max(max(t) for t in tapes)+1)
    choices = [{d: [(2*a+1, 2*t[(i+d)%len(t)]) for i,a in enumerate(t)]
                for d in range(1,len(t)) if not unit or math.gcd(d,len(t))==1} for t in tapes]
    stats = Counter()
    def visit(labels,dom,path):
        stats['nodes'] += 1
        if time.perf_counter()-start>limit:
            raise TimeoutError
        while max(labels):
            old = labels
            for i,rs in dom.items():
                if not rs:
                    return None
                joint = [closure(labels,choices[i][d]) for d in rs]
                labels = code(zip(*joint))
            stats['rounds'] += 1
            if old==labels:
                break
        if not max(labels):
            stats['closed_depth_'+str(len(path))] += 1
            return None
        if not dom:
            return dict(labels=labels,path=path)
        index = min(dom,key=lambda i:(sum(max(closure(labels,choices[i][d])) for d in dom[i])/len(dom[i]),i))
        for d in dom[index]:
            sub = {j:[k for k in rs if not common or (k-d)%math.gcd(len(tapes[index]),len(tapes[j]))==0]
                   for j,rs in dom.items() if j!=index}
            found = visit(closure(labels,choices[index][d]),sub,path+[(index,d)])
            if found:
                return found
        return None
    # Preserve panel indices when iterating over a restricted domain.
    witness = visit(tuple(range(count)),{i:list(row) for i,row in enumerate(choices)},[])
    return dict(counterexample=witness,stats=stats)


def binary(tapes,unit=False,common=False):
    # L variables 1..q, R variables q+1..2q. Complement a putative cut so L0 is false.
    q = max(map(max,tapes))+1
    v = 2*q
    earlier = []
    with Solver(name='cadical195') as s:
        s.add_clause([-1])
        s.add_clause(list(range(2,v+1)))
        for t in tapes:
            n = len(t)
            options = []
            for d in range(1,n):
                if unit and math.gcd(n,d)!=1:
                    continue
                v += 1
                options.append(v)
                for j,a in enumerate(t):
                    l,r = a+1, t[j-d]+q+1
                    s.add_clause([-v,-l,r])
                    s.add_clause([-v,l,-r])
                if common:
                    for m,k,u in earlier:
                        if n!=m and (k-d)%math.gcd(n,m):
                            s.add_clause([-v,-u])
                earlier.append((n,d,v))
            s.add_clause(options)
        return s.solve()


def tiny_checks():
    total = 0
    for n,m in [(3,4),(4,5)]:
        for x,y in itertools.product(partitions(n),partitions(m)):
            expected = any(max(endpoints([(x,jump(n,d)),(y,jump(m,e))])[0])>0
                           for d in range(1,n) for e in range(1,m))
            assert expected==binary([x,y])==(solve([x,y])['counterexample'] is not None)
            total += 1
    return total


if __name__=='__main__':
    start = time.perf_counter()
    results = dict(tiny=tiny_checks())
    tapes = eyes()
    for unit,common in [(False,False),(True,False),(True,True)]:
        name = f'{unit=},{common=}'
        summary = solve(tapes,unit,common)
        print(name,summary,flush=True)
        assert binary(tapes,unit,common)==(summary['counterexample'] is not None)
        results[name] = summary
        if summary['counterexample'] is None:
            break
    print(results['tiny'],time.perf_counter()-start)
    (out/'shared.json').write_text(json.dumps(results)+'\n')
