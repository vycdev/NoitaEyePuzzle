"""Plan count table sizes. Factor translation removes one local coordinate."""
from collections import defaultdict, Counter
from itertools import combinations
from graph import diff
from model834 import Packet, cell, P, prepare


def simplify(m, left):
    rows = defaultdict(dict)
    for (p, i), mask in left.items():
        rows[p][i] = mask
    multi, singles = [], []
    for line in rows.values():
        u = tuple(sorted(line))
        if len(u) == 1:
            singles.append(bin(line[u[0]]).count('1'))
        elif len(u) != 2 or diff(line[u[0]], line[u[1]], m) != (1 << m)-1:
            multi.append((u, [line[i] for i in u]))
    return multi, singles


def order(scopes, reverse=False):
    edges = [set(u) for u in scopes]
    result = []
    while edges:
        nb = defaultdict(set)
        for e in edges:
            for i in e:
                nb[i].update(e-{i})
        def key(v):
            fill = sum(1 for i,j in combinations(nb[v],2) if j not in nb[i])
            return (fill,len(nb[v]),-v) if reverse else (len(nb[v]),fill,v)
        v = min(nb, key=key)
        result.append((v, len(nb[v])))
        edges = [e for e in edges if v not in e]
        if len(nb[v]) > 1:
            edges.append(nb[v])
    return result


if __name__ == '__main__':
    w, _ = prepare(True)
    for cid in P.IDS:
        d = Packet(cell(cid), w)
        print(cid, end=' ')
        for l in list(range(2, 13))+[None]:
            a, _ = d.graph(l)
            if not all(a.values()):
                print('-',end=' ')
                continue
            multi, _ = simplify(d.c.A, a)
            o = order([u for u,s in multi])
            print(str(max([n for _,n in o], default=0))+'/'+str(max([len(u) for u,s in multi], default=0)),end=' ')
        print()
