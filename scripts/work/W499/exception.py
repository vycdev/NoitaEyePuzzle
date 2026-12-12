"""Upper bounds for matching the sole differential survivor. No Eye labels."""
import itertools
from collections import Counter, defaultdict
import json
import math
import time
import screen as sc


def constraints(s,edges,u,v,m):
    # Work only on components touched by equalities. Other classes are singletons.
    graph = defaultdict(list)
    for i,j in edges:
        a,b = s[i],s[j]
        if a==b and (u[i]-u[j])%m:
            return 'loop'
        graph[a].append((b,u[i]-u[j]))
        graph[b].append((a,u[j]-u[i]))
    coords = {}
    groups = 0
    for root in graph:
        if root in coords:
            continue
        groups += 1
        coords[root] = (root,0)
        stack = [root]
        values = {0}
        while stack:
            a = stack.pop()
            for b,d in graph[a]:
                val = (coords[a][1]+d)%m
                if b in coords:
                    if coords[b]!=(root,val):
                        return 'contradiction'
                else:
                    if val in values:
                        return 'same-rank'
                    values.add(val)
                    coords[b] = (root,val)
                    stack.append(b)
    for row in (u,v):
        used = set()
        for i,c in enumerate(s):
            root,dx = coords.get(c,(c,0))
            used.add((root,(dx+row[i])%m))
        # edges represent a spanning forest of the desired output partition
        if len(used)!=len(s)-len(edges):
            return 'extra'
    return len(graph)-groups,groups


def closure(s,edges,u,v,m):
    # Floyd closure propagated by a separate path enumeration on the touched vertices.
    nodes = set(s[i] for e in edges for i in e)
    d = {(x,x):0 for x in nodes}
    for i,j in edges:
        d[s[i],s[j]] = (u[i]-u[j])%m
        d[s[j],s[i]] = (u[j]-u[i])%m
    for c in nodes:
        for a in nodes:
            if (a,c) not in d:
                continue
            for b in nodes:
                if (c,b) in d:
                    value = (d[a,c]+d[c,b])%m
                    assert d.setdefault((a,b),value)==value
    assert all(x==y or value for (x,y),value in d.items())
    for i,j in itertools.combinations(range(len(s)),2):
        a,b = s[i],s[j]
        if a!=b and (a,b) not in d:
            continue
        for row in (u,v):
            assert ((row[i]-row[j])%m==d.get((a,b),0))==((i,j) in edges)
    return len(nodes)-len(edges)


def small():
    checked = Counter()
    for m in (7,9):
        for u,v in [([0,1,2,4],[0,2,2,5]),([0,2,4,0],[0,1,4,m-1])]:
            edges = [(0,2),(1,3)]
            for s in set(map(sc.shape,itertools.product(range(4),repeat=4))):
                status = constraints(s,edges,u,v,m)
                d = len(set(s))
                hits = 0
                for inj in itertools.permutations(range(m),d):
                    checked['assignments'] += 1
                    if all(sc.shape([(inj[c]+g)%m for c,g in zip(s,row)])==bytes([0,1,0,1])
                           for row in (u,v)):
                        hits += 1
                checked['hits'] += hits
                if isinstance(status,str):
                    assert hits==0
                else:
                    rank,groups = status
                    assert hits*math.perm(m-groups,rank)<=math.perm(m,d)
                    assert hits*math.perm(m-d+rank,rank)<=math.perm(m,d)
    assert checked['hits']
    return checked


def scan(sources,edges,u,v):
    counts = Counter()
    weak = strong = 0
    examples = set()
    for s in sources:
        d = len(set(s))
        if d>22:
            continue
        status = constraints(s,edges,u,v,83)
        counts[str(status)] += 1
        if isinstance(status,str):
            continue
        rank,groups = status
        assert rank==4
        if status not in examples:
            assert closure(s,edges,u,v,83)==groups
            assert constraints(s,edges,v,u,83)==status
            examples.add(status)
        weak += 1/math.perm(83-d+rank,rank)
        strong += 1/math.perm(83-groups,rank)
    return dict(counts=counts,windows=sum(counts.values()),
                upper=weak/sum(counts.values())*82/32,
                root_first_upper=strong/sum(counts.values())*82/32)


if __name__=='__main__':
    begin = time.perf_counter()
    result = dict(toy=small())
    data = json.loads((sc.OUT/'geometry.json').read_text())
    target, = [a for w in ('24','26') for a in data[w]['A'] if a['possible']]
    assert target['possible']==[[7,9]]
    edges = [tuple(e) for e in target['repeats']]
    wheels = sc.offsets(26)
    u,v = wheels[7],wheels[9]
    ds = [(u[j]-u[i])%83 for i,j in edges]
    assert ds==[(v[j]-v[i])%83 for i,j in edges]
    checks = [sum(x*y for x,y in zip(ds,z))%83 for z in itertools.product((-1,0,1),repeat=4) if any(z)]
    assert len(checks)==80 and 0 not in checks
    result.update(differences=ds,universal=82/32/math.perm(79,4))
    result['A'] = scan(sc.sample(26,'A')[0],edges,u,v)
    for bank in ('EN','FI'):
        text = b'\x1d'.join(sc.gate.halves(bank))
        result[bank] = scan((text[i:i+26] for i in range(len(text)-25)),edges,u,v)
        assert result[bank]['windows']==data['26']['K'][bank]['tested']
    result['seconds'] = time.perf_counter()-begin
    print(result)
    (sc.OUT/'exception.json').write_text(json.dumps(result,indent=1)+'\n')
