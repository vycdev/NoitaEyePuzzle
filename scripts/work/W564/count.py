"""Counts by sparse variable elimination. Never retain witnesses."""
from collections import defaultdict
from itertools import product
from math import prod
from time import perf_counter
import json
import subprocess
from late import tables,projection,conflict,constraints,S,t


def merge(f,g):
    # Sparse natural join over the shared variable set
    left,rows = f
    right,other = g
    shared = [x for x in right if x in left]
    extra = [x for x in right if x not in left]
    join = [left.index(x) for x in shared]
    match = [right.index(x) for x in shared]
    copy = [right.index(x) for x in extra]
    idx = defaultdict(list)
    for key,v in other.items():
        idx[tuple(key[i] for i in match)].append((tuple(key[i] for i in copy),v))
    out = {}
    for key,v in rows.items():
        for tail,w in idx.get(tuple(key[i] for i in join),()):
            out[key+tail] = v*w
    return left+extra,out


def count(c,m,s,l):
    tables = []
    for k in range(l,len(c)):
        terms = {}
        for y,z in product(range(m),repeat=2):
            x = (c[k]+y+z)%83
            if x<m:
                terms[(x,y,z)] = 1
        tables.append(([k,k-s,k-l],terms))
    total = 1
    pending = set(range(len(c)))
    while pending:
        _,k = min((len({i for q,_ in tables if j in q for i in q}),j) for j in pending)
        pending.remove(k)
        active = sorted([f for f in tables if k in f[0]],key=lambda f:len(f[1]))
        tables = [f for f in tables if k not in f[0]]
        if not active:
            total *= m
            continue
        agg = active[0]
        for f in active[1:]:
            agg = merge(agg,f)
        scope,rows = agg
        h = scope.index(k)
        summed = defaultdict(int)
        for key,v in rows.items():
            summed[key[:h]+key[h+1:]] += v
        if not summed:
            return 0
        if len(scope)==1:
            total *= summed[()]
        else:
            tables.append((scope[:h]+scope[h+1:],summed))
    return total


def audit(batch):
    data = ''.join(' '.join(map(str,[len(c),m,s,l,*c]))+'\n' for c,m,s,l in batch)
    vals = list(map(int,subprocess.check_output(['generated/work_W564/residue'],input=data,text=True).split()))
    counts = [count(*case) for case in batch]
    assert [v%1000000007 for v in counts]==vals
    return counts


def main():
    start = perf_counter()
    tiny = []
    exact = []
    for i in range(64):
        r = t.rng('Count',i)
        s,l = [(1,2),(1,3),(2,3),(2,4)][i%4]
        p = r.choices(range(3),k=7)
        c = [0]*l+[(p[k]-p[k-s]-p[k-l])%83 for k in range(l,7)]
        if i%8>=4:
            c[-1] = r.randrange(83)
        tiny.append((c,3,s,l))
        exact.append(sum(all((v[k]-v[k-s]-v[k-l])%83==c[k] for k in range(l,7))
                         for v in product(range(3),repeat=7)))
    assert audit(tiny)==exact
    proj = tables(-1,-1)
    x = [c[66:] for c in t.base558.packet()[2]]
    sizes = []
    reflected = set()
    for u,v in product(range(1,83),range(83)):
        z = [[(u*k+v)%83 for k in row] for row in x]
        if all(projection(c,proj) for c in z) and not any(conflict(constraints(c,'PP',-1,-1),S,len(c)) for c in z):
            sizes.append(audit([(c,30,4,33) for c in z]))
            reflected.add((u,v))
    assert len(sizes)==2 and sizes[0]==sizes[1]
    assert all((-u%83,(-29-v)%83) in reflected for u,v in reflected)
    out = dict(counts=sizes[0],joint=prod(sizes[0]),bits=prod(sizes[0]).bit_length(),
               seconds=perf_counter()-start)
    print(out)
    (t.DEST/'counts.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
