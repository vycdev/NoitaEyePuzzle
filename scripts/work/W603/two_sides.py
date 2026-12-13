"""Upper bounds when both source and wire phase may matter."""
from collections import defaultdict
from functools import lru_cache
import itertools
import json
import time

from deal import D, OUT, inputs, audit_books, MENU, emit, route, SIZES
from bounds import arc, histogram, partition

PERMS = list(itertools.permutations(range(5)))
TIPS = (PERMS[0],(1,0,2,3,4))


def nested(seq,orders):
    if not orders:
        return list(seq)
    return [v for j in orders[0] for v in nested(seq[j::5],orders[1:])]


def ranks(n,orders):
    """Compute each cell's offset by walking up from the innermost deal."""
    r = list(range(n))
    if not orders:
        return r
    for i in range(n):
        pos = i//(5**len(orders))
        for level in reversed(range(len(orders))):
            step = 5**level
            size = (n-1-i%step)//step+1
            q,rem = divmod(size,5)
            digit = i//step%5
            first = orders[level][:orders[level].index(digit)]
            pos += len(first)*q+sum(j<rem for j in first)
        r[i] = pos
    return r


def literal(n,orders,inverse):
    path = sorted(range(n),key=lambda i:tuple(o.index(i//5**k%5)
                                             for k,o in enumerate(orders)))
    return sorted(range(n),key=path.__getitem__) if inverse else path


def pair_groups(path):
    bins = defaultdict(list)
    for t,i in enumerate(path):
        bins[t%5,i%5].append(t)
    return tuple(sorted(map(tuple,bins.values())))


def patterns(label):
    return tuple(sorted(tuple(j for j,x in enumerate(label) if x==v)
                        for v in set(label)))


def subdeals(n):
    assert n<=27
    tips = TIPS if n>25 else TIPS[:1]
    bank = {}
    counts = []
    for depth in range(4):
        seen = set()
        for orders in itertools.product(*(PERMS,PERMS,tips)[:depth]):
            at = ranks(n,orders)
            deal = nested(list(range(n)),orders)
            assert all(at[v]==i for i,v in enumerate(deal))
            code = partition(at)
            if code not in bank:
                assert at==literal(n,orders,True)
                bank[code]=patterns(code)
            seen.add(code)
        counts.append(len(seen))
    return bank,counts


def direct(n):
    bank = {}
    for o in PERMS:
        sizes = tuple(len(range(j,n,5)) for j in o)
        path = literal(n,(o,),False)
        groups = pair_groups(path)
        # Reconstruct using consecutive intervals without any deal.
        pos = 0
        parts = []
        for m in sizes:
            parts.extend(tuple(range(pos+j,pos+m,5)) for j in range(min(m,5)))
            pos += m
        assert groups==tuple(sorted(parts))
        bank[sizes]=groups
    return bank


def evaluator(row):
    @lru_cache(None)
    def loss(group):
        x = [row[i] for i in group]
        count = arc(x)
        assert count==histogram(x)
        return count
    return lambda pattern:sum(loss(group) for group in pattern)


def analyze(row,banks):
    n = len(row)
    blocks = direct(n)
    measure = evaluator(row)
    forward = min(map(measure,blocks.values()))
    first = []
    columns = []
    for j in range(5):
        seq = row[j::5]
        measure = evaluator(seq)
        bank = banks[len(seq)]
        first.append(min(map(measure,bank.values())))
        columns.append({k:measure(v) for k,v in bank.items()})
    shared = []
    for depth in range(4):
        best = n
        tips = TIPS if n>125 else TIPS[:1]
        for orders in itertools.product(*(PERMS,PERMS,tips)[:depth]):
            value = sum(col[c] for col,c in zip(columns,codes(n,orders)))
            best = min(best,value)
        shared.append(best)
    assert sum(first)<=min(shared)
    return dict(blocks=len(blocks),forward=forward,inv_depth=shared,
                inv_relaxed=first,minimum=min(forward,min(shared)),
                relaxed=min(forward,sum(first)))


@lru_cache(None)
def subcode(n,orders):
    return partition(ranks(n,orders))


def codes(n,orders):
    return [subcode(len(range(j,n,5)),orders) for j in range(5)]


def check():
    tiny = 0
    for n in (6,9,13):
        for a,b in itertools.product(PERMS,repeat=2):
            assert pair_groups(literal(n,(a,b),False))==pair_groups(literal(n,(a,),False))
            assert pair_groups(literal(n,(a,b),True))==pair_groups(literal(n,(D,b),True))
            tiny+=1
    full = 0
    for n in SIZES:
        for i,a in enumerate(PERMS):
            orders = (a,PERMS[(i+23)%120],PERMS[119-i],TIPS[i%2])
            for depth in range(1,5):
                o = orders[:depth]
                assert pair_groups(literal(n,o,False))==pair_groups(literal(n,(a,),False))
                path = literal(n,o,True)
                assert path==ranks(n,o)
                assert [partition(path[j::5]) for j in range(5)]==codes(n,o[1:])
                full+=1
    cases = 0
    for book in audit_books().values():
        for n in SIZES:
            p = list(book[1][:n])
            for m in MENU:
                offsets = emit([0]*n,m)
                path = route(n,*m[:2])
                # Distinct extra cell for every phase pair, including interaction.
                wire = [(p[i]+offsets[t]+offsets[i]+(i%5)*(t%5))%83 for t,i in enumerate(path)]
                assert evaluator(wire)(pair_groups(path))==0
                cases+=1
    return tiny,full,cases


def main():
    start = time.monotonic()
    report = dict(controls=check())
    rows = inputs()[2]
    sizes = sorted(set(len(r[j::5]) for r in rows for j in range(5)))
    banks = {}
    report['subcounts']={}
    for n in sizes:
        banks[n],counts = subdeals(n)
        report['subcounts'][n]=[counts,len(banks[n])]
    report['panels']=[analyze(row,banks) for row in rows]
    report['seconds']=time.monotonic()-start
    print(report)
    (OUT/'paired.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    main()
