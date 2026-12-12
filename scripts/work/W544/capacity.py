"""Enumerate all nonadjacent sign pools. No letter identities or alignment."""
from collections import Counter
import json
from itertools import combinations
import random
import time
from screen import digest, eyes, write, OUT


def inventory(ys):
    counts = list(map(Counter,ys))
    labels = sorted(set().union(*counts))
    return labels,{x:tuple(c[x] for c in counts) for x in labels}


def enumerate_pools(ys,demands,closed):
    labels,weight = inventory(ys)
    allowed = set(labels)-({y[-1] for y in ys} if closed else set())
    later = {x:{z for z in allowed if z>x} for x in allowed}
    for y in ys:
        for x,z in zip(y,y[1:]):
            if x in allowed and z in allowed:
                later[min(x,z)].discard(max(x,z))
    hist = Counter()
    best = [0]
    hits = [0]*len(demands)
    floors = list(map(sum,demands))
    def visit(pool,n,total):
        hist[n]+=1
        size = sum(total)
        if size>best[0]:
            best[0]=size
        for k,f in enumerate(floors):
            if size>=f and all(a>=b for a,b in zip(total,demands[k])):
                hits[k]+=1
        for x in pool:
            visit(pool & later[x],n+1,tuple(map(int.__add__,total,weight[x])))
    visit(allowed,0,(0,)*len(ys))
    return [dict(hist),best[0],hits]


def branch(ys,demands,closed):
    labels = sorted({x for y in ys for x in y},key=lambda x:-sum(y.count(x) for y in ys))
    if closed:
        labels = [x for x in labels if all(x!=y[-1] for y in ys)]
    bits = {x:1<<i for i,x in enumerate(labels)}
    nbr = [0]*len(labels)
    for y in ys:
        for j in range(1,len(y)):
            a,b = y[j-1:j+1]
            if a in bits and b in bits:
                nbr[labels.index(a)] |= bits[b]
                nbr[labels.index(b)] |= bits[a]
    # Carry the panel totals as base-256 digits (each panel <256).
    value = [int.from_bytes(bytes(y.count(x) for y in ys),'little') for x in labels]
    freq = [sum(y.count(x) for y in ys) for x in labels]
    hist = Counter()
    hits = [0]*len(demands)
    bound = min(map(sum,demands))
    def split(rest,n,score,totals):
        if not rest:
            hist[n]+=1
            if score>=bound:
                v = totals.to_bytes(len(ys),'little')
                for i,d in enumerate(demands):
                    hits[i]+=all(x<=z for x,z in zip(d,v))
            return score
        low = rest & -rest
        r = rest-low
        i = low.bit_length()-1
        return max(split(r,n,score,totals),split(r&~nbr[i],n+1,score+freq[i],totals+value[i]))
    capacity = split((1<<len(labels))-1,0,0,0)
    return [dict(hist),capacity,hits]


def check():
    for trial in range(24):
        rng = random.Random(int(digest(f'W544|pool|{trial}'.encode()),16))
        ys = [[rng.randrange(4) if j%2==0 else rng.randrange(4,9) for j in range(2*n)]
              for n in (6,8,10)]
        d = [[6,8,10],[7,8,10]]
        for closed in [False,True]:
            valid = []
            for n in range(10):
                for sub in combinations(range(9),n):
                    if any(not any(x in y for y in ys) for x in sub):
                        continue
                    if closed and any(y[-1] in sub for y in ys):
                        continue
                    if any(a in sub and b in sub for y in ys for a,b in zip(y,y[1:])):
                        continue
                    valid.append((n,[sum(x in sub for x in y) for y in ys]))
            hits = [sum(all(a>=b for a,b in zip(v,row)) for _,v in valid) for row in d]
            assert hits[0] and not hits[1]
            expected = [dict(Counter(n for n,v in valid)),max(sum(v) for n,v in valid),hits]
            assert enumerate_pools(ys,d,closed)==expected==branch(ys,d,closed)


if __name__=='__main__':
    tic = time.perf_counter()
    check()
    ys = eyes()
    data = json.loads((OUT/'roles.json').read_text())
    demands = [[a[3] for a in v['panels']] for v in data.values()]
    results = {'order':list(data),'demands':demands}
    for closed in [True,False]:
        a = enumerate_pools(ys,demands,closed)
        print(closed,a,time.perf_counter()-tic,flush=True)
        assert a==branch(ys,demands,closed)
        results['closed' if closed else 'open']=a
    write('capacity',results)
    print(time.perf_counter()-tic)
