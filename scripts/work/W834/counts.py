"""Count feasible digit vectors, forgetting multiplicity of the pair table."""
import sys
import json
from time import monotonic
from itertools import product
from collections import defaultdict, Counter
from math import prod
from model834 import Packet, cell, P, prepare, save, OUT, compare, rng
from widths import simplify, order
from graph import shift, bits


def tables(m, multi):
    for scope, masks in multi:
        t = {}
        for point in product(range(m), repeat=len(scope)-1):
            s = masks[0]
            for a,x in zip(masks[1:],point):
                s &= shift(a,x,m)
            t[point] = int(bool(s))
        yield scope, t


def count(m,n,left):
    if not all(left.values()):
        return 0, 0
    multi, _ = simplify(m, left)
    factors = list(tables(m,multi))
    ops = 0
    scale = 1
    for v, width in order([u for u,t in factors]):
        attached = [(u,t) for u,t in factors if v in u]
        factors = [(u,t) for u,t in factors if v not in u]
        rest = sorted(set().union(*(set(u) for u,t in attached)) - {v})
        assert len(rest) == width and 1 <= width <= 4
        # The first remaining digit can be set to zero in this table only.
        indexes = {x:i for i,x in enumerate(rest+[v])}
        views = [([indexes[x] for x in u],t) for u,t in attached]
        sums = {}
        ops += m**width
        for others in product(range(m),repeat=width-1):
            point = [0,*others,0]
            total = 0
            for value in range(m):
                point[-1] = value
                ways = 1
                for indices,t in views:
                    offset = point[indices[0]]
                    ways *= t[tuple((point[i]-offset) % m for i in indices[1:])]
                    if not ways:
                        break
                total += ways
            sums[others] = total
        n -= 1
        if width == 1:
            scale *= sums[()]
        else:
            factors.append((tuple(rest),sums))
    return scale * m**n, ops


def second(m,phases,right):
    """Row output sums directly generate all allowed offsets. Last digit as reference.
    Sparse tables are indexed by base-m numbers with zero entries missing."""
    rows = defaultdict(list)
    for (p,i),s in right.items():
        rows[p].append((i,s))
    factors = []
    ones = prod(len(row[0][1]) for row in rows.values() if len(row) == 1)
    for row in rows.values():
        if len(row) == 1:
            continue
        variables, possible = zip(*row)
        support = {}
        for point in product(*possible):
            k = 0
            for digit in point[:-1]:
                k = m*k + (digit-point[-1]) % m
            support[k] = 1
        if not support:
            return 0, ones, 0
        if len(support) < m**(len(row)-1):
            factors.append((variables,support))
    if not ones:
        return 0, ones, 0
    sums = 1
    remaining = set(phases)
    steps = 0
    while factors:
        links = defaultdict(set)
        for group,tab in factors:
            for vertex in group:
                links[vertex].update(group)
        drop = min(links, key=lambda x:(len(links[x]),-x))
        others = sorted(links[drop]-{drop}, reverse=True)
        assert len(others) <= 4
        incident = [(v,s) for v,s in factors if drop in v]
        factors = [(v,s) for v,s in factors if drop not in v]
        incident.sort(key=lambda t:len(t[1]) / m**(len(t[0])-1))
        remaining.remove(drop)
        cache = {}
        steps += m**len(others)
        for key,digits in enumerate(product(range(m),repeat=len(others)-1)):
            chosen = dict(zip(others, digits+(0,)))
            acc = 0
            for x in range(m):
                chosen[drop] = x
                way = 1
                for group,table in incident:
                    idx = 0
                    ref = chosen[group[-1]]
                    for y in group[:-1]:
                        idx = m*idx + (chosen[y]-ref) % m
                    way *= table.get(idx,0)
                    if way == 0:
                        break
                acc += way
            if acc:
                cache[key] = acc
        if len(others) > 1:
            factors.append((others, cache))
        else:
            sums *= cache.get(0,0)
    return sums*m**len(remaining), ones, steps


def tiny():
    r = rng('counts')
    for test in range(500):
        m = (4,6)[test % 2]
        n = r.randrange(1,6)
        b = {}
        for p in range(r.randrange(1,8)):
            for i in r.sample(range(n),r.randint(1,min(3,n))):
                b[p,i] = set(r.sample(range(m),r.randrange(m+1)))
        a = {e:bits(v) for e,v in b.items()}
        def works(d):
            common = defaultdict(lambda:set(range(m)))
            for (p,i),s in b.items():
                common[p] &= {(x-d[i]) % m for x in s}
                if not common[p]:
                    return False
            return True
        truth = sum(works(d) for d in product(range(m),repeat=n))
        assert count(m,n,a)[0] == truth == second(m,range(n),b)[0]
    return 500


def measure(d, length):
    m = d.c.A
    a, b = d.graph(length)
    phases = range(length) if length else range(1,max(map(len,d.ys)))
    first, steps = count(m,len(phases),a)
    value, lower, ops = second(m,phases,b)
    multi, single = simplify(m,a)
    assert first == value and prod(single) == lower
    return dict(n=len(phases), count=first, singles=len(single), multiplicity=lower,
                rows=len(multi), entries=[steps,ops])


def run():
    start = monotonic()
    toy = tiny()
    print('toy counts',toy,flush=True)
    old = json.loads((OUT/'main.json').read_text())
    w,_ = prepare(True)
    rows, totals = {}, {}
    admitted = {(tag,cid):z for tag,cid,z in old['comparisons']}
    for tag,wires,perm in compare(w):
        if tag == 'eyes':
            break
        pairs = {}
        for cid in range(48):
            if (tag,cid) not in admitted:
                continue
            d = Packet(cell(cid,perm),wires,perm)
            z = measure(d,2)
            status = dict(zip(old['order'],admitted[tag,cid]))
            assert (z['count'] > 0) == (status['2']=='yes')
            left, right = d.graph(None)
            assert all(left.values()) == all(right.values()) == (status['clock']=='yes')
            pairs[cid] = z['count']//d.c.A
        totals[tag] = pairs
    for oldrow in old['eyes']:
        cid = oldrow['cid']
        d = Packet(cell(cid),w)
        rows[cid] = line = {}
        for l in list(range(1,13))+[None]:
            name = str(l) if l else 'clock'
            z = line[name] = measure(d,l)
            if l:
                z['primitive'] = z['count'] - sum(line[str(k)]['primitive'] for k in range(1,l) if l%k == 0)
                assert z['primitive'] >= 0 and z['primitive'] % d.c.A == 0
            if l != 1:
                assert bool(z['count']) == (oldrow['tests'][name]['status']=='yes')
            else:
                assert not z['count']
        print(cid, [round(z['count']/d.c.A**z['n'],5) for z in line.values()],monotonic()-start,flush=True)
    save('counts', dict(wall=monotonic()-start,toy=toy,comparisons=totals,eyes=rows))


if __name__ == '__main__':
    run()
