"""One sign omitted, one common unit, homophones allowed."""
import itertools
import json
import math
import time
from collections import Counter
from pysat.solvers import Solver
from circle import crt, eyes, out, partitions, sizes
from partial import incidence, masks
from shared import closure


def selector(tapes,omit,syms):
    q = len(syms)
    count = 2*q
    ids = {x:i+1 for i,x in enumerate(syms)}
    rows = []
    with Solver(name='cadical195') as s:
        s.add_clause([-1])
        s.add_clause(list(range(2,count+1)))
        for t in tapes:
            n = len(t)
            options = {}
            for d in range(1,n):
                if math.gcd(n,d)>1:
                    continue
                count += 1
                options[d] = count
                for m,earlier in rows:
                    g = math.gcd(n,m)
                    for e,v in earlier.items():
                        if (d-e)%g:
                            s.add_clause([-count,-v])
                for i,a in enumerate(t):
                    b = t[(i+d)%n]
                    if omit not in (a,b):
                        x,y = q+ids[a],ids[b]
                        s.add_clause([-count,-x,y])
                        s.add_clause([-count,x,-y])
            rows.append((n,options))
            s.add_clause(list(options.values()))
        if not s.solve():
            return None
        true = set(v for v in s.get_model() if v>0)
        return next(crt([(n,[d for d,v in options.items() if v in true]) for n,options in rows]))


def branches(count,edges):
    # Edges are indexed by backward jump. Negating the common jump just
    # permutes the allowed domains. Fix E3 and mod 4, then no coupling remains.
    columns = [{d:masks(count,row[d-1]) for d in range(1,n) if math.gcd(n,d)==1}
               for n,row in zip(sizes,edges)]
    top = (1<<count)-1
    assert math.lcm(*(math.gcd(a,b) for a,b in itertools.combinations(sizes,2)))==180
    for d,p in columns[4].items():
        if 2*d>135:
            continue
        for r in (1,3):
            x = next(k for k in range(d,540,135) if k%4==r)
            dom = [[m for e,m in col.items() if (e-x)%math.gcd(n,540)==0]
                   for n,col in zip(sizes,columns)]
            assert all(dom)
            giant = max(p,key=int.bit_count)
            prev = 0
            while giant!=prev:
                prev = giant
                todo = top^giant
                while todo:
                    bit = todo&-todo
                    i = bit.bit_length()-1
                    todo ^= bit
                    if any(all(m[i]&giant for m in row) for row in dom):
                        giant |= bit
            yield giant,dom,x


def independent(count,edges):
    stages = Counter()
    for giant,dom,_ in branches(count,edges):
        free = ((1<<count)-1)^giant
        stages[free.bit_count()] += 1
        if free.bit_count()>18:
            raise RuntimeError('need further partition branching')
        # If a cut exists, complement it so the entire giant is zero.
        subset = free
        while subset:
            ones = [i for i in range(count) if subset>>i&1]
            if all(any(all((m[i]&subset)==m[i] for i in ones) for m in row) for row in dom):
                return True,stages
            subset = (subset-1)&free
    return False,stages


def tiny():
    cases = 0
    for x,y in itertools.product(partitions(3),partitions(4)):
        for a in set(x+y):
            if len(set(x+y))==1:
                continue
            syms,edges = incidence([x,y],a)
            expected = any(max(closure(range(2*len(syms)),edges[0][-d%3-1]+edges[1][-d%4-1]))>0
                           for d in (1,5,7,11))
            assert expected==(selector([x,y],a,syms) is not None)
            cases += 1
    return cases


if __name__=='__main__':
    stamp = time.perf_counter()
    report = dict(tiny=tiny(),cases={})
    tapes = eyes()
    for a in range(83):
        assert time.perf_counter()-stamp<600
        syms,edges = incidence(tapes,a)
        count = 2*len(syms)
        d = selector(tapes,a,syms)
        if d is None:
            ok,stats = independent(count,edges)
            assert not ok and sum(stats.values())==72
            result = dict(branches=stats)
        else:
            assert math.gcd(d,math.lcm(*sizes))==1
            classes = closure(range(count),itertools.chain.from_iterable(
                row[-(d%n)] for n,row in zip(sizes,edges)))
            assert max(classes)>0
            result = dict(jump=d,classes=1+max(classes))
        report['cases'][a] = result
        print(a,result,time.perf_counter()-stamp,flush=True)
        (out/'unit_partial.json').write_text(json.dumps(report)+'\n')
