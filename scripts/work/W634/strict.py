"""Balance the observed color classes, then pack disjoint near-perfect matchings."""
import json
import time
from bank import rng, graph
from check import read_csv, OUT
from run import save


def balance(classes):
    rows = [set(map(tuple, r)) for r in classes]
    switches = 0
    while True:
        a, b = max(rows, key=len), min(rows, key=len)
        if len(a) <= len(b)+1:
            return [sorted(r) for r in rows], switches
        adj = {}
        for x,y in a|b:
            adj.setdefault(x, set()).add(y)
            adj.setdefault(y, set()).add(x)
        for start in sorted(adj):
            if len(adj[start]) != 1:
                continue
            path = set()
            v, prev = start, None
            while adj[v]-{prev}:
                u, = adj[v]-{prev}
                path.add(tuple(sorted((u,v))))
                v, prev = u, v
            if len(path & a) > len(path & b):
                a ^= path
                b ^= path
                switches += 1
                break
        else:
            raise ValueError('missing surplus component')


def pack(classes, edges, rep):
    rand = rng('strict', rep)
    forbidden = [set() for _ in range(83)]
    for x,y in edges:
        forbidden[x].add(y)
        forbidden[y].add(x)
    byes, bank = set(), []
    for row in classes:
        p = list(range(83))
        for x,y in row:
            p[x],p[y] = y,x
        free = {x for x in range(83) if p[x] == x}
        if not free-byes:
            return
        bye = rand.choice(sorted(free-byes))
        byes.add(bye)
        free.remove(bye)
        while free:
            x = max(sorted(free), key=lambda v: (len(free & forbidden[v]),rand.random()))
            free.remove(x)
            targets = free-forbidden[x]
            if not targets:
                return
            y = max(sorted(targets), key=lambda v: (len(free & forbidden[v]),rand.random()))
            free.remove(y)
            p[x], p[y] = y, x
            forbidden[x].add(y)
            forbidden[y].add(x)
        bank.append(p)
    return bank


def audit(bank, classes, edges):
    assert len(bank) == len(classes) and len(bank) > 0
    for p,row in zip(bank,classes):
        assert sorted(p) == list(range(83))
        assert sum(i == x for i,x in enumerate(p)) == 1
        assert all(p[p[i]] == i for i in range(83))
        assert all(p[x] == y and p[y] == x for x,y in row)
    for col in zip(*bank):
        assert len(set(col)) == len(bank)
    assert max(map(len,classes))-min(map(len,classes)) <= 1
    assert sorted(e for row in classes for e in row) == sorted(edges)


def main():
    start = time.perf_counter()
    toy = [[(2*i-v)%83 for v in range(83)] for i in range(32)]
    test = [[(v,x) for v,x in enumerate(p) if v<x] for p in toy]
    audit(toy, test, set(sum(test,[])))
    # Distinct fixed points, both rows still involutions, one common swap.
    bad = [p.copy() for p in toy]
    a,b = test[1][1]
    c,d = bad[0][a],bad[0][b]
    bad[0][a],bad[0][b],bad[0][c],bad[0][d] = b,a,d,c
    assert c != a and d != b
    try:
        audit(bad, [[] for _ in toy], set())
    except AssertionError:
        pass
    else:
        raise ValueError('collision missed')
    packet = [r[1:] for r in read_csv()]
    out = []
    for t,p in enumerate(json.loads((OUT/'eye.json').read_text())):
        classes, switches = balance(p['classes'])
        edges = graph(packet,t)
        for rep in range(256):
            bank = pack(classes, edges, 256*t+rep)
            if bank:
                audit(bank, classes, edges)
                assert len(bank) == p['minimum']
                for b in packet:
                    for x,y in zip(b[t:],b[t+1:]):
                        assert sum(r[x] == y and r[y] == x for r in bank) == 1
                out.append(dict(classes=classes, bank=bank, switches=switches, attempt=rep))
                print(t,switches,rep,sorted(map(len,classes)))
                break
        else:
            raise RuntimeError('strict cap')
    save('strict',out)
    print('total',time.perf_counter()-start)


if __name__ == '__main__':
    main()
