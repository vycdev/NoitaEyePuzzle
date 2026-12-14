"""Finite-alphabet collision bounds. Does not read ranks or pick names."""
import csv
import time
import json
from itertools import combinations,product
from collections import Counter,defaultdict
from math import comb
from inputs726 import w, OUT, atlas, dump
from trim import TIES,union,repair
from check726 import Partition


def rank5(a,b):
    # Number of successful unions, stopping at five.
    parent = {}
    count = 0
    for x,y in zip(a,b):
        if x==y:
            continue
        while x in parent:
            x = parent[x]
        while y in parent:
            y = parent[y]
        if x!=y:
            parent[x] = y
            count += 1
            if count==5:
                return 5
    return count


def peer(x,y):
    # Nine distinct endpoints of non-loop edges imply rank at least five.
    # Otherwise count connected vertices minus connected components.
    comp = {}
    n = 0
    for u,v in zip(x,y):
        if u!=v:
            if comp.get(u,u)!=comp.get(v,v):
                n += 1
                a,b = comp.get(u,u),comp.get(v,v)
                comp[u] = comp[v] = a
                for z in comp:
                    if comp[z]==b:
                        comp[z] = a
            if len(comp)>=9:
                return 5
    return min(n,5)


def power(graph,classes,far,q):
    # Delete a minimum-degree vertex, use the reverse order for counting.
    nodes = set().union(*graph)
    adj = {v:set() for v in nodes}
    for a,b in graph:
        adj[a].add(b)
        adj[b].add(a)
    k = 0
    order = []
    while adj:
        v = min(adj,key=lambda v:len(adj[v]))
        k = max(k,len(adj[v]))
        order.append(v)
        for u in adj.pop(v):
            adj[u].remove(v)
    # Check order in the forward direction. No actual colours.
    done = set()
    for v in reversed(order):
        assert sum(v in edge and bool(done.intersection(edge)) for edge in graph)<=k
        done.add(v)
    s = q-k
    lower = 0
    if s>0 and s**5>far:
        lower = s**classes if not far else (s**5-far)*s**(classes-5)
    return k,lower


def estimate(blocks,classes):
    edges = set()
    free = 0
    buckets = defaultdict(list)
    for h,events in blocks.items():
        buckets[len(h)].append(h)
        for (u,t),(v,s) in combinations(events,2):
            if u!=v:
                edges.add(tuple(sorted((u,v))))
                free += int(t!=s)
    needed = len(edges)
    counts = Counter()
    for histories in buckets.values():
        for h,g in combinations(histories,2):
            r = rank5(h,g)
            assert r>0 and r==peer(h,g)
            counts[r] += 1
            if r<5:
                a,b = next((x,y) for x,y in zip(h,g) if x!=y)
                edges.add(tuple(sorted((a,b))))
    assert sum(counts.values())==sum(comb(len(h),2) for h in buckets.values())
    values = [power(edges,classes,counts[5],q) for q in (27,30,37)]
    return [classes,len(blocks),needed,len(edges),values[0][0],free,
            *(counts[j] for j in range(1,6)),*(n.bit_length()-1 for _,n in values)]


def tiny():
    # Exhaust all colourings of six variables, three unequal histories and
    # a current-letter inequality. Include a rank-5 chain.
    ex = []
    strings = [(0,1,2,3,4),(1,2,3,4,5),(0,1,2,3,5),(2,0,1,4,3)]
    for h in combinations(strings,3):
        for a,b in combinations(range(6),2):
            guards = {(a,b)}
            n = 0
            for x,y in combinations(h,2):
                r = rank5(x,y)
                assert r==peer(x,y)
                if r<5:
                    guards.add(tuple(sorted(next((i,j) for i,j in zip(x,y) if i!=j))))
                else:
                    n += 1
            for q in (3,4):
                _,bound = power(guards,6,n,q)
                true = 0
                for col in product(range(q),repeat=6):
                    if col[a]!=col[b] and len({tuple(col[i] for i in word) for word in h})==3:
                        true += 1
                assert true>=bound
                ex.append((true,bound))
    return len(ex),sum(b>0 for _,b in ex)


def geometry(pairs,z,d,lengths,prefix):
    sites = [(i,c) for i,n in enumerate(lengths) for c in range(z,n)]
    eq = Partition(sites)
    given = list(pairs)
    for a,b,n in prefix:
        given.extend(((a,c),(b,c)) for c in range(z,n+1))
    for a,b in given:
        eq.combine(a,b)
    # Cross-check using W721's event classes.
    tags = eq.labels()
    ref = {x:x for x in sites}
    for cl in w.classes(given):
        for e in cl:
            ref[e] = cl[0]
    assert ref==tags
    labels = {a:j for j,a in enumerate(sorted(set(tags.values())))}
    blocks = defaultdict(set)
    for i,n in enumerate(lengths):
        names = [labels[tags[i,c]] for c in range(z,n)]
        for t,x in enumerate(names):
            blocks[tuple(names[max(0,t-d):t])].add((x,t))
    return estimate(blocks,len(labels))


def main():
    start = time.monotonic()
    toy = tiny()
    at = atlas()
    fix = repair(at)
    with open(w.MSG_PATH) as f:
        panels = json.load(f)['messages']
        lengths = [len(panels[k]['values']) for k in w.NAMES]
    prefix = json.loads(TIES.read_text())['opening_pairs']
    tasks = set()
    for kind,name in [('raw','extended'),('repair','trim')]:
        with (OUT/(name+'.tsv')).open() as f:
            for r in csv.DictReader(f,delimiter='\t'):
                if r['set']=='R' or r.get('trim','repair')!='repair':
                    continue
                z = 1 if ('c1' in r['trace'] or 'F3' in r['trace']) else 3
                assert r['inverse']=='0'
                tasks.add((kind,r['set'],r['k'],z,int(r['first'])))
    out = []
    for kind,g,mode,z,d in sorted(tasks):
        pairs = union(at if kind=='raw' else fix,g)
        v = geometry(pairs,z,d,lengths,prefix)
        out.append([kind,g,mode,z,d,*v])
        print(kind,g,mode,z,d,v,flush=True)
    with (OUT/'counting.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('layout group k start d classes h required guards degeneracy avoid r1 r2 r3 r4 r5plus log27 log30 log37'.split())
        wr.writerows(out)
    dump('counting.json',dict(tiny=toy,seconds=round(time.monotonic()-start,3)))


if __name__=='__main__':
    main()
