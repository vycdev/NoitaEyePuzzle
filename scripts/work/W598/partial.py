"""Partial shared dictionaries. All unbound positions are still circular sites."""
import itertools
import json
import time
from collections import defaultdict
from pysat.solvers import Solver
from circle import eyes, names, out, partitions
from shared import closure


def incidence(tapes, omit):
    symbols = sorted(set(itertools.chain(*tapes))-{omit})
    ids = {x:i for i,x in enumerate(symbols)}
    edges = [[[(2*ids[a]+1,2*ids[t[i-d]]) for i,a in enumerate(t)
               if a in ids and t[i-d] in ids] for d in range(1,len(t))] for t in tapes]
    return symbols,edges


def masks(count,edges):
    partition = closure(range(count),edges)
    blocks = defaultdict(int)
    for i,c in enumerate(partition):
        blocks[c] |= 1<<i
    return tuple(blocks[c] for c in partition)


def prove(count,edges):
    # For every panel and endpoint collect possible connected components.
    # A component which always meets the growing class is forced into it.
    panels = [[masks(count,es) for es in row] for row in edges]
    tests = [[] for _ in range(count)]
    for panel in panels:
        for i,col in enumerate(zip(*panel)):
            if (1<<i) not in col:
                minimal = []
                for block in sorted(set(col),key=int.bit_count):
                    if not any(prev&block==prev for prev in minimal):
                        minimal.append(block)
                tests[i].append(minimal)
    top = (1<<count)-1
    def propagate(giant,chosen):
        old = 0
        while old!=giant:
            old = giant
            free = top^giant
            while free:
                bit = free&-free
                free ^= bit
                i = bit.bit_length()-1
                if any(p[i]&giant for p in chosen) or any(
                        all(m&giant for m in choices) for choices in tests[i]):
                    giant |= bit
        return giant
    order = sorted(panels,key=lambda row:sum(len(set(p)) for p in row)/len(row))
    unresolved = []
    collision = count>=4
    for i,p in enumerate(order[0]):
        g = propagate(max(p,key=int.bit_count),[p])
        if g!=top:
            unresolved.append((i,g))
            if (g&(g>>1)&(top//3)).bit_count()<2:
                collision = False
    if len(order)>1 and len(unresolved)<=12:
        left = []
        for i,g in unresolved:
            if any(propagate(g,[order[0][i],q])!=top for q in order[1]):
                left.append(i)
        unresolved = left
    return len(unresolved),collision


def cut(tapes,omit,symbols,edges):
    # Independent clauses using two contiguous banks with forward shifts.
    q = len(symbols)
    ids = {x:i+1 for i,x in enumerate(symbols)}
    v = 2*q
    with Solver(name='cadical195') as s:
        s.add_clause([-1])
        s.add_clause(list(range(2,v+1)))
        options = []
        for t in tapes:
            choices = []
            for d in range(1,len(t)):
                v += 1
                choices.append(v)
                for i,a in enumerate(t):
                    b = t[(i+d)%len(t)]
                    if a!=omit and b!=omit:
                        u,w = q+ids[a],ids[b]
                        s.add_clause([-v,-u,w])
                        s.add_clause([-v,u,-w])
            s.add_clause(choices)
            options.append(choices)
        if not s.solve():
            return None
        true = set(x for x in s.get_model() if x>0)
        jumps = [next(i for i,v in enumerate(row,1) if v in true) for row in options]
        joined = list(itertools.chain.from_iterable(row[-d] for row,d in zip(edges,jumps)))
        assert max(closure(range(2*q),joined))>0
        return jumps


def tiny():
    cases = 0
    for a,b in itertools.product(partitions(3),partitions(4)):
        for omit in set(a+b):
            if len(set(a+b))==1:
                continue
            syms,edges = incidence([a,b],omit)
            count = 2*len(syms)
            feasible = [closure(range(count),x+y) for x,y in itertools.product(*edges)]
            exact = any(max(f)>0 for f in feasible)
            unresolved,collision = prove(count,edges)
            assert exact==(cut([a,b],omit,syms,edges) is not None)
            assert unresolved or not exact
            if collision:
                assert all(len(set(zip(f[::2],f[1::2])))<len(syms) for f in feasible)
            cases += 1
    return cases


if __name__=='__main__':
    start = time.perf_counter()
    report = dict(tiny=tiny(),cases={})
    all_t = eyes()
    for i in range(-9,83):
        assert time.perf_counter()-start<900
        tapes = [t for k,t in enumerate(all_t) if k!=i+9]
        omit = i if i>=0 else None
        key = names[i+9] if i<0 else str(i)
        syms,edges = incidence(tapes,omit)
        unresolved,collision = prove(2*len(syms),edges)
        counter = cut(tapes,omit,syms,edges)
        assert unresolved or counter is None
        report['cases'][key] = dict(retained=len(syms),open_branches=unresolved,
                                    forced_duplicate=collision,counterexample=counter)
        print(key,unresolved,collision,counter,time.perf_counter()-start,flush=True)
        (out/'partial.json').write_text(json.dumps(report)+'\n')
