"""Necessary conditions before any permanent-bit branch. Forward and backward checks."""
import itertools as it
import time
from collections import Counter
from model import COPY, cells, save, slots, tables, wires
from independent import Reference, digits


def cover_one(tab,events):
    # A full y yields a two-endpoint edge. In/out-degree <=1 as maps are permutations.
    edges = {tab[2][y]:tab[3][y] for y in events}
    assert len(edges) == len(set(edges.values())) == len(events)
    sizes, total = [], 0
    while edges:
        starts = set(edges) - set(edges.values())
        v = min(starts or edges)
        count = 0
        while v in edges:
            v = edges.pop(v)
            count += 1
        sizes.append(count if starts else -count)
        total += (count+1)//2
    return total,sorted(sizes)


def audit_cover(ref,events):
    # Independent DP over undirected *simple* components, with loops forced.
    graph = {}
    for y in events:
        a,b = (ref.rank(y,(i,)) for i in (0,1))
        graph.setdefault(a,set()).add(b)
        graph.setdefault(b,set()).add(a)
    total = 0
    while graph:
        root = min(graph,key=lambda x:len(graph[x]))
        path, node = [],root
        while node is not None:
            path.append(node)
            node = next((v for v in graph[node] if v not in path),None)
        cost = {(0,0):0,(1,1):1}
        for v in path[1:]:
            step = Counter()
            for (p,q),n in cost.items():
                for j in (0,1):
                    if j or q:
                        step[p,j]=min(step.get((p,j),999),n+j)
            cost=step
        total += min(n for (p,q),n in cost.items() if p or q or path[-1] not in graph[root])
        for v in path:
            del graph[v]
    return total


def paired(ys,tab,m,start,split,end,copy,baseline=False):
    """Project to two histories. No bit permanence across time in this relaxation."""
    n = 1<<m
    def advance(h,b):
        return n+(2*h+b)%n
    def rank(i,k,h):
        return tab[h][ys[i][k-start]]
    states = {(h,h) for h in range(n,2*n)}
    layers = []
    for k in range(split,end):
        before = states
        states = set()
        viable = set()
        for u,v in before:
            same = rank(0,k,u)==rank(1,k,v)
            if k in copy and not same:
                continue
            viable.add((u,v))
            for a,b in it.product(range(2),repeat=2):
                if a!=b and (k in copy or (same and not baseline)):
                    continue
                states.add((advance(u,a),advance(v,b)))
        layers.append([len(before),len(viable),len(states),sum(u!=v for u,v in viable)])
    return layers


def backward(ref,ws,split,end,copy):
    """Reverse viability on explicit bit suffixes instead of packed state ids."""
    histories = list(it.product((0,1),repeat=ref.m))
    good = set(it.product(histories,repeat=2))
    seqs = [list(ref.y(w)) for w in ws[:2]]
    for k in range(end-1,split-1,-1):
        earlier = set()
        possible = [{h:ref.rank(seq[k-ref.frame],h) for h in histories} for seq in seqs]
        for a,b in good:
            for i,j in it.product((0,1),repeat=2):
                x,y = (i,)+a[:-1],(j,)+b[:-1]
                if possible[0][x]==possible[1][y]:
                    if a[-1]!=b[-1]:
                        continue
                elif k in copy:
                    continue
                earlier.add((x,y))
        good=earlier
    return len([1 for a,b in good if a==b])


def check(cell,ws,split=25,end=50,copy=COPY,toy=False):
    start,m = cell.start,cell.width
    assert split-start>=m
    tab = tables(cell)
    ys = [slots(cell,w) for w in ws]
    ref = Reference(cell,toy)
    assert tab==ref.tables() and ys==list(bytes(ref.y(w)) for w in ws)
    events = set(b''.join(y[m:] for y in ys))
    result = dict(events=len(events))
    if m==1:
        bound,series = cover_one(tab,events)
        assert bound == audit_cover(ref,events)
        result.update(bound=bound,series=series)
    trace = paired(ys,tab,m,start,split,end,copy)
    roots = backward(ref,ws,split,end,copy)
    assert bool(trace[-1][2])==bool(roots)
    result.update(windows=trace,roots=roots,
                  first_empty=next((k for k,t in enumerate(trace,split) if not t[1]),None))
    return result


def main():
    begin = time.perf_counter()
    ws = digits()
    assert ws==wires()
    data = {}
    for c in cells():
        entry = check(c,ws)
        data[c.name]=entry
        print(c.name,entry.get('bound','-'),entry['first_empty'],entry['roots'],
              *(entry['windows'][k-25] for k in (29,37)))
    save('bounds.json',dict(records=data,seconds=time.perf_counter()-begin))


if __name__=='__main__':
    main()
