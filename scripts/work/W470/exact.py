"""Follow-up E. Count finite null packets by adjacency inclusion-exclusion."""
from fractions import Fraction
from functools import lru_cache
from math import comb, prod
from collections import defaultdict
from screen import (OUT, load, graphs, project, certificate, subset, control, screen, rng, pair_witness,
                    clean, itertools, Counter, time, json)
from phase import reset, continuous
from controls import sparse


def components(edges):
    remaining = set(sum(edges, ()))
    while remaining:
        group = {min(remaining)}
        while True:
            new = group | {z for e in edges if group.intersection(e) for z in e}
            if group==new:
                break
            group = new
        remaining -= group
        yield sorted(group)


def linked(labels, counts, edges, seam):
    # In a connected nontrivial component any internal double is forbidden
    # already by at least one incident projection. No adjacency glue needed.
    incidences = [sum(1<<j for j,e in enumerate(edges) if x in e) for x in labels]
    high = [sum(1<<j for j,e in enumerate(edges) if x==e[1]) for x in labels]

    @lru_cache(None)
    def count(left, seen, latest):
        if not any(left):
            return 1
        total = 0
        for i,n in enumerate(left):
            if n and not (seen & incidences[i] & ~(latest ^ high[i])):
                nxt = list(left)
                nxt[i] -= 1
                total += count(tuple(nxt), seen|incidences[i],
                               (latest & ~incidences[i])|high[i])
        return total
    initial = tuple(counts[x] for x in labels)
    bad = 0
    if seam in labels and counts[seam]:
        i = labels.index(seam)
        nxt = list(initial)
        nxt[i] -= 1
        bad = count(tuple(nxt),incidences[i],high[i])
    return sum(initial), count(initial,0,0), bad


def ways(row, seam, edges):
    counts = Counter(row)
    # Each option describes a chain of b units, signed multiplicity,
    # and signed multiplicity starting with the seam sign.
    chains = []
    for group in components(edges):
        n,total,bad = linked(group,counts,edges,seam)
        if n:
            chains.append([(n,total,bad)])
        for x in group:
            counts.pop(x,None)
    for x,n in counts.items():
        choices = []
        for b in range(1,n+1):
            sign = (-1)**(n-b)*comb(n-1,b-1)
            choices.append((b,sign,sign if x==seam else 0))
        chains.append(choices)
    # State by total units, counting all interleavings and those beginning
    # with a forbidden unit. One leading unit is fixed in the latter.
    dp = {0:(1,0)}
    for options in chains:
        nxt = defaultdict(lambda:[0,0])
        for a,(t,f) in dp.items():
            for b,u,v in options:
                cell = nxt[a+b]
                cell[0] += t*u*comb(a+b,b)
                cell[1] += f*u*comb(a+b-1,b) + t*v*comb(a+b-1,a)
        dp = nxt
    return sum(t-f for t,f in dp.values())


def tiny():
    tests = 0
    patterns = [[],[(0,1)],[(0,1),(2,3)],[(0,1),(0,2)],
                [(0,1),(0,2),(1,2)],[(0,1),(0,2),(0,3)]]
    for multiplicities in itertools.product(range(3),repeat=4):
        row = [x for x,n in enumerate(multiplicities) for _ in range(n)]
        orders = set(itertools.permutations(row))
        for seam in [0,2,4]:
            legal = [r for r in orders if clean((seam,)+r)]
            for edges in patterns:
                expected = sum(all(pair_witness([r],*e) is None for e in edges) for r in legal)
                assert ways(row,seam,edges)==expected
                tests += 1
    return tests


def plant(bodies, labels, pairs):
    g = rng('ceiling',0)
    packet = []
    for r in bodies:
        while True:
            s = r.copy()
            tail = s[24:]
            g.shuffle(tail)
            s[24:] = tail
            for e in pairs:
                idx = [j for j in range(24,len(s)) if s[j] in e]
                a,b = e
                start = int(tail.count(a)<tail.count(b))
                if tail.count(a)==tail.count(b):
                    start = g.randrange(2)
                for j,k in enumerate(idx):
                    s[k] = e[(start+j)%2]
            if clean(s):
                break
        assert s[:24]==r[:24] and Counter(s)==Counter(r)
        packet.append(s)
    stats,graph = screen(packet,labels,True)
    assert set(pairs)<=set(graph['test']) and stats['test']['size']==len(pairs)
    return dict(pairs=pairs,packet=packet,edges=graph['test'])


def odd_controls(bodies,labels):
    for i in range(24):
        pairs,packet = sparse(bodies,labels,i)
        for fn in (reset,continuous):
            rows = [r[24:] for r in packet]
            for e in pairs:
                phase = 0
                for r in rows:
                    if fn==reset:
                        phase = 0
                    for j,x in enumerate(r):
                        if x in e:
                            r[j] = e[phase]
                            phase ^= 1
            assert set(pairs)<=set(fn(rows,graphs(rows,labels)['strict']))
    # Force odd counts on multiple panels for a direct distinction.
    for fn,other in [(reset,continuous),(continuous,reset)]:
        rows = [[0,1,0] if fn==reset or j%2==0 else [1,0,1] for j in range(9)]
        assert fn(rows,[(0,1)]) and not other(rows,[(0,1)])


def main():
    start = time.monotonic()
    checks = tiny()
    bodies,labels = load()
    rows = [r[24:] for r in bodies]
    ok = [e for e in graphs(rows,labels)['exposed']
          if all(abs(r.count(e[0])-r.count(e[1]))<=1 for r in rows)]
    subsets = [[e for j,e in enumerate(ok) if mask>>j&1] for mask in range(1<<len(ok))]
    mass = [1]*len(subsets)
    for r in bodies:
        for i,edges in enumerate(subsets):
            mass[i] *= ways(r[24:],r[23],edges)
    denom = mass[0]
    single = [float(Fraction(mass[1<<i],denom)) for i in range(len(ok))]
    for j in range(len(ok)):
        for mask in range(len(subsets)):
            if not mask>>j&1:
                mass[mask] -= mass[mask|(1<<j)]
    assert sum(mass)==denom and min(mass)>=0
    law = Counter()
    for edges,w in zip(subsets,mass):
        law[subset(edges)] += w
    probs = {k:float(Fraction(w,denom)) for k,w in law.items()}
    print(checks,ok,probs,single,flush=True)
    witness = plant(bodies,labels,certificate(ok)['pairs'])
    odd_controls(bodies,labels)
    result = dict(edges=ok, marginal=single, checks=checks, probabilities=probs,
                  counts=dict(law), total=denom, witness=witness, seconds=time.monotonic()-start)
    print(result['seconds'])
    (OUT/'exact.json').write_text(json.dumps(result)+'\n')


if __name__ == '__main__':
    main()
