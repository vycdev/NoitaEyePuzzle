"""Directed counts and constructive minimum, with small exhaustive controls."""
from collections import Counter, defaultdict, deque
from itertools import product
from math import prod, factorial
from screen import OUT, BODY_NAMES, eyes, score, exhaustive, distances
import json,time


def determinant(a):
    prev = 1
    for i in range(len(a)-1):
        p = a[i][i]
        assert p>0  # nonsingular M-matrix, leading principal minors positive
        for j in range(i+1,len(a)):
            for k in range(i+1,len(a)):
                a[j][k],r = divmod(p*a[j][k]-a[j][i]*a[i][k],prev)
                assert not r
        prev = p
    return a[-1][-1] if a else 1


def analyze(x):
    root = x[-1]
    out = defaultdict(list)
    inc = defaultdict(list)
    arcs = Counter(zip(x,x[1:]))
    for u,v in zip(x,x[1:]):
        out[u].append(v)
        inc[v].append(u)
    keys = sorted(set(x)-{root})
    matrix = [[(len(out[i]) if i==j else 0)-arcs[i,j] for j in keys] for i in keys]
    count = determinant(matrix)
    factor = factorial(len(out[root]))*prod(factorial(len(out[v])-1) for v in keys)
    copies = prod(map(factorial,arcs.values()))
    trails,rem = divmod(count*factor,copies)
    assert not rem
    q,d = deque([root]),{root:0}
    while q:
        v = q.popleft()
        for u in inc[v]:
            if u not in d:
                d[u] = d[v]+1
                q.append(u)
    depth = sum(d.values())
    best = {u:[v for v in out[u] if d[v]+1==d[u]] for u in keys}
    ways = prod(map(len,best.values()))
    choices = prod(len(out[u]) for u in keys)
    free = prod(len(set(out[u])) for u in keys)
    stacks = {u:list(vs) for u,vs in out.items()}
    for u,vs in best.items():
        stacks[u].remove(min(vs))
        stacks[u].insert(0,min(vs))
    y = [x[0]]
    while stacks[y[-1]]:
        y.append(stacks[y[-1]].pop())
    assert y[-1]==root and Counter(zip(y,y[1:]))==arcs
    assert score(y)==(depth,len(keys))
    raw = score(x)[0]
    info = dict(vertices=len(keys),options=choices,simple_options=free,trees=count,
                trails=trails,minimum=depth,optimal_trees=ways,slack=raw-depth,witness=y)
    if choices<=10**7:
        hist = Counter()
        for vs in product(*(out[u] for u in keys)):
            ds = distances(dict(zip(keys,vs)),root)
            if len(ds)>len(keys):
                hist[sum(ds.values())]+=1
        assert sum(hist.values())==count and min(hist)==depth and hist[depth]==ways and hist[raw]
        info['histogram']=hist
    return info


if __name__=='__main__':
    t = time.monotonic()
    for case in json.loads((OUT/'controls.json').read_text())['tiny']:
        x = list(map(int,case['walk']))
        a,b = exhaustive(x)
        row = analyze(x)
        assert row['trails']==sum(a.values()) and row['histogram']==b
    packet = {}
    for name,b in zip(BODY_NAMES,eyes()):
        packet[name] = analyze(b[24:])
        print(name,{k:v for k,v in packet[name].items() if k not in ('witness','histogram')},flush=True)
    (OUT/'minimum.json').write_text(json.dumps(dict(packet=packet,seconds=time.monotonic()-t),indent=2)+'\n')
