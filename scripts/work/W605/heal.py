"""Finite two-reader conditions independent of the Eye trial."""
from collections import defaultdict, deque
from trial import MENU, replay, save
import time


def graph(m):
    word,d,s,h = m
    offsets = [s*(ord(c)-64) for c in word[::d]]
    n = len(word)
    table = replay.transitions(m)
    neighbors = {}
    invisible = {}
    for i,a in enumerate(offsets):
        for j,b in enumerate(offsets):
            if i==j:
                continue
            successors = set()
            for x in range(30):
                if h=='x':
                    successors.add(((i+1+x)%n,(j+1+(x+a-b)%83)%n))
                else:
                    successors.add(((i+1+x)%n,(j+1+x)%n))
            for t,layer in enumerate(table):
                observed = set()
                for y,(x,u) in enumerate(layer[i]):
                    if x>=30:
                        continue
                    w,v = layer[j][y]
                    assert (w==x)==(a==b)
                    observed.add((u,v))
                assert observed==successors
            neighbors[i,j] = successors
            invisible[i,j] = successors if a==b else set()
    return neighbors,invisible


def solve(edges):
    # Reverse breadth first from the diagonal.
    predecessors = defaultdict(set)
    for p,row in edges.items():
        for q in row:
            predecessors[q].add(p)
    dist = {p:0 for p in predecessors if p[0]==p[1]}
    work = deque(dist)
    while work:
        q = work.popleft()
        for p in predecessors[q]:
            if p not in dist:
                dist[p] = dist[q]+1
                work.append(p)
    # Eliminate noncyclic sinks, excluding diagonal destinations.
    degree = {p:sum(q in edges for q in row) for p,row in edges.items()}
    todo = deque(p for p in edges if not degree[p])
    while todo:
        for p in predecessors[todo.popleft()]:
            degree[p] -= 1
            if not degree[p]:
                todo.append(p)
    survive = {p for p in edges if degree[p]}
    # Independent exact-length reachability and survival iteration.
    first,live = {},set(edges)
    for k in range(1,len(edges)+2):
        layer = {p:k for p,row in edges.items() if p not in first and
                 any(q[0]==q[1] or q in first for q in row)}
        step = {p for p,row in edges.items() if row & live}
        first.update(layer)
        if not layer and step==live:
            break
        live = step
    assert survive==live and first=={p:v for p,v in dist.items() if v}
    return first,live


def main():
    start = time.perf_counter()
    results = []
    for m in MENU:
        edges,silent = graph(m)
        first,live = solve(edges)
        _,hidden = solve(silent)
        assert hidden=={p for p in silent if p in silent[p]}
        if m[-1]=='y':
            assert not first
        values = [len(edges),len(first),max(first.values(),default=None),len(live),len(hidden)]
        results.append(values)
        print(m,values,flush=True)
    save('heal.json',results)
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
