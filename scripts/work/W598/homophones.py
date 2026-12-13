"""Sharp bounds for two models of homophony, independent dictionaries."""
from collections import Counter
import json
import math
import time
from circle import endpoints, eyes, names, out, partitions, sizes, jump, crt


def cost(pairs):
    counts = Counter(pairs)
    return sum(counts.values())-len(counts), max(counts.values())


def measure(t,d):
    classes,_ = endpoints([(t,jump(len(t),d))])
    hist = Counter(zip(classes[::2],classes[1::2]))
    # Independent closure by repeatedly identifying letter colors in a vector.
    x = list(range(len(t)))
    first = {}
    for i,a in enumerate(t):
        j = first.setdefault(a,i)
        for k in (0,d):
            u,v = x[(i+k)%len(t)],x[(j+k)%len(t)]
            if u!=v:
                x = [v if y==u else y for y in x]
    by_sign = {}
    for a,p in zip(t,zip(x,x[d:]+x[:d])):
        assert by_sign.setdefault(a,p)==p
    assert sorted(hist.values())==sorted(Counter(by_sign.values()).values())
    return cost(by_sign.values())


def direct(t,d,x):
    seen = {}
    for i,a in enumerate(t):
        pair = x[i],x[(i+d)%len(x)]
        if seen.setdefault(a,pair)!=pair:
            return None
    return cost(seen.values())


def optimize(tables,field):
    # Compress only by residues mod all pairwise gcds incident to each length.
    combine = [sum,max][field]
    local = []
    for n,table in zip(sizes,tables):
        h = math.lcm(*(math.gcd(n,m) for m in sizes if m!=n))
        best = {}
        for d,c in table.items():
            if math.gcd(n,d)==1:
                if d%h not in best or c[field]<table[best[d%h]][field]:
                    best[d%h] = d
        local.append((n,list(best.values())))
    def score(d):
        return combine([row[d%n][field] for n,row in zip(sizes,tables)])
    optimum,witness = min((score(d),d) for d in crt(local))
    # Independent incremental DP: retain the accumulated residue only modulo
    # the part of its period that the remaining lengths can still observe.
    states = {0:0}
    period = 1
    for i,(n,table) in enumerate(zip(sizes,tables)):
        next_states = {}
        shared = math.gcd(period,n)
        period = math.lcm(period,n)
        future = math.gcd(period,math.lcm(*sizes[i+1:]))
        for x,value in states.items():
            for d,c in table.items():
                if math.gcd(d,n)!=1 or (d-x)%shared:
                    continue
                # Find future residue by sequential trials modulo the small overlap.
                r = next(k for k in range(future) if (k-d)%math.gcd(future,n)==0
                         and (k-x)%math.gcd(future,math.lcm(*sizes[:i]))==0)
                next_states[r] = min(next_states.get(r,math.inf),combine([value,c[field]]))
        states = next_states
    assert states == {0:optimum}
    return dict(bound=optimum,jump=witness,residues=[witness%n for n in sizes])


if __name__=='__main__':
    start = time.perf_counter()
    tiny = 0
    for n in range(2,7):
        patterns = list(partitions(n))
        for d in range(1,n):
            for t in patterns:
                opts = [c for x in patterns if (c:=direct(t,d,x))]
                assert measure(t,d)==tuple(map(min,zip(*opts)))
                tiny += 1
    tables = []
    for name,t in zip(names,eyes()):
        n = len(t)
        table = {d:measure(t,d) for d in range(1,n)}
        tables.append(table)
        print(name,len(set(t)),*[tuple(map(min,zip(*(c for d,c in table.items()
                  if not unit or math.gcd(d,n)==1)))) for unit in (True,False)])
    joint = [optimize(tables,i) for i in range(2)]
    print(joint,tiny,time.perf_counter()-start)
    (out/'homophones.json').write_text(json.dumps(dict(tiny=tiny,joint=joint,panels=dict(zip(names,tables))))+'\n')
