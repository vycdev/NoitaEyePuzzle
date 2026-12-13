"""Pack the complement of the strict rows into a complete reciprocal Latin table."""
import time
import json
from itertools import combinations_with_replacement
from collections import Counter
from bank import rng
from check import read_csv, OUT
from run import save


def residual(rows):
    g = [set(range(84))-{x} for x in range(84)]
    for p in rows:
        for x,y in enumerate(p):
            if x <= y:
                if x==y:
                    y = 83
                g[x].remove(y)
                g[y].remove(x)
    assert all(len(s)==83-len(rows) for s in g)
    return g


def match(g,rand):
    # A partial matching plus one active unmatched vertex. Replacing
    # a matched neighbor's old edge leaves its former partner active.
    partner = [None]*84
    active = set(range(84))
    while active:
        v = rand.choice(sorted(active))
        active.remove(v)
        for _ in range(800):
            free = g[v]&active
            if free:
                w = rand.choice(sorted(free))
                partner[v],partner[w] = w,v
                active.remove(w)
                break
            w = rand.choice(sorted(g[v]))
            displaced = partner[w]
            partner[w],partner[v] = v,w
            v = displaced
        else:
            return
    return partner


def finish(g):
    # Two remaining colors require alternate edges on even cycles.
    colors = [[None]*84 for _ in range(2)]
    for x in range(84):
        if colors[0][x] is not None:
            continue
        v,prev,c = x,None,0
        while True:
            w = min(g[v]-{prev})
            colors[c][v],colors[c][w] = w,v
            prev,v,c = v,w,1-c
            if v==x:
                break
        if c:
            return
    return colors


def audit(rows,bank):
    assert bank[:len(rows)] == rows and len(bank)==83
    assert all(sorted(col)==list(range(83)) for col in zip(*bank))
    for p in bank:
        assert sorted(p)==list(range(83))
        assert all(p[p[i]]==i for i in range(83))
        assert sum(x==v for x,v in enumerate(p))==1
    # Independent triangular enumeration, including all loops.
    census = Counter()
    for row in bank:
        arcs = set(enumerate(row))
        assert {(b,a) for a,b in arcs}==arcs
        census.update((a,b) for a,b in arcs if a<=b)
    assert census == Counter(combinations_with_replacement(range(83),2))


def extend(rows,t):
    start = time.process_time()
    failures = Counter()
    for rep in range(256):
        assert time.process_time()-start<120
        rand = rng('Latin-'+str(t),rep)
        g = residual(rows)
        factors = []
        while len(g[0])>2:
            p = match(g,rand)
            if p is None:
                failures[len(g[0])] += 1
                break
            for i,v in enumerate(p):
                g[i].remove(v)
            factors.append(p)
        else:
            last = finish(g)
            if last:
                bank = rows+[[x if y==83 else y for x,y in enumerate(p[:83])]
                            for p in factors+last]
                audit(rows,bank)
                assert time.process_time()-start<120
                print(t,rep,failures)
                return dict(bank=bank,attempt=rep,failures=failures)
            failures[2] += 1
    raise RuntimeError('Latin extension UNKNOWN')


if __name__ == '__main__':
    start = time.perf_counter()
    toy = [[(2*i-v)%83 for v in range(83)] for i in range(32)]
    test = extend(toy,'test')['bank']
    test[-1] = test[-2]
    try:
        audit(toy,test)
    except AssertionError:
        pass
    else:
        raise ValueError('duplicate missed')
    packet = [r[1:] for r in read_csv()]
    results = []
    for t,item in enumerate(json.loads((OUT/'strict.json').read_text())):
        result = extend(item['bank'],t)
        for b in packet:
            for x,y in zip(b[t:],b[t+1:]):
                matches = [i for i,p in enumerate(result['bank']) if p[x]==y and p[y]==x]
                assert len(matches)==1 and matches[0]<32
        results.append(result)
    save('latin',results)
    print('total',time.perf_counter()-start)
