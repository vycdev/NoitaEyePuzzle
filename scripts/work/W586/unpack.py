"""Exhaust arbitrary gaps in one panel, and any common start on distinct panels."""
from itertools import permutations,product,combinations
from math import comb
from collections import Counter,defaultdict
from time import perf_counter
import json
from list_test import OUT,data,legal,rng,code,shuffle
from replay import raw
from signs import other,spellings,pairs


def index(p):
    bypair,byrank = defaultdict(list),defaultdict(list)
    for j,x in enumerate(p):
        for a in range(2,len(x)):
            bypair[x[a-1:a+1]].append((j,a))
            byrank[x[a]].append((j,a))
    repeated = [(r,s) for group in bypair.values() for r,s in permutations(group,2)]
    # Independent route using all physical position pairs.
    direct = []
    cells = [(j,a) for j,x in enumerate(p) for a in range(2,len(x))]
    for (j,a),(k,b) in combinations(cells,2):
        if p[j][a]==p[k][b] and p[j][a-1]==p[k][b-1]:
            direct.extend([((j,a),(k,b)),((k,b),(j,a))])
    assert sorted(repeated)==sorted(direct)
    return repeated,byrank


def layout(p,anchors,lens,starts,d):
    spans = []
    for (j,a),n,k in zip(anchors,lens,starts):
        s = a-k
        if s<1 or s+n>len(p[j]):
            return
        if d:
            if spans and s!=spans[0][1] or any(j==r for r,u,v in spans):
                return
        elif any(j!=r or s<v and u<s+n for r,u,v in spans):
            return
        spans.append((j,s,s+n))
    return spans


def indexed(p,idx,lens,starts,d):
    repeated,byrank = idx
    for r,s in repeated:
        if not layout(p,(r,s),lens,starts,d):
            continue
        j,a = r
        group = byrank[p[j][a]]
        for t in group:
            if not layout(p,(r,s,t),lens,starts,d):
                continue
            for u in group:
                spans = layout(p,(r,s,t,u),lens,starts,d)
                if spans:
                    yield tuple(spans)


def direct(p,lens,starts,d):
    # Enumerate independently by panel (single) or common start (distributed).
    buckets = defaultdict(lambda: [[],[],[],[]])
    for i,(length,k) in enumerate(zip(lens,starts)):
        for j,y in enumerate(p):
            for a in range(1,len(y)-length+1):
                buckets[(a if d else j,y[a+k])][i].append((j,a,a+length))
    for group in buckets.values():
        if all(group):
            for r,s in product(*group[:2]):
                if p[r[0]][r[1]+starts[0]-1]!=p[s[0]][s[1]+starts[1]-1]:
                    continue
                if d and r[0]==s[0] or not d and r[1]<s[2] and s[1]<r[2]:
                    continue
                for t,u in product(*group[2:]):
                    cells = (r,s,t,u)
                    if d:
                        if len({c[0] for c in cells})==4:
                            yield cells
                    else:
                        ordered = sorted(cells)
                        if all(v[2]<=w[1] for v,w in zip(ordered,ordered[1:])):
                            yield cells


def verify(p,q,parts,alt,cells):
    x = b''.join(p[j][a:b] for j,a,b in cells)
    y = [q[j][k] for j,a,b in cells for k in range(a,b)]
    good = code(x)==code(''.join(parts))
    assert good==(pairs(y)==pairs(sum(alt,[])))
    return good


def test(p,i):
    g = rng('unpack',i)
    d = i%2
    one,bits = i%3,g.randrange(256)
    t = spellings(one,bits,range(4))
    alt,s = other(one,bits,range(4))
    lens = tuple(map(len,t))
    cells = []
    a = 34 if d else 2
    j = g.randrange(9)
    for k in g.sample(range(9),4):
        b = a+lens[len(cells)]
        cells.append((k if d else j,a,b))
        if not d:
            a = b+g.randrange(2,7)
    base = shuffle(p,g)
    names = sorted(set(''.join(t)))
    while True:
        lut = dict(zip(names,g.sample(range(83),len(names))))
        x = list(map(bytearray,base))
        for (j,a,b),line in zip(cells,t):
            x[j][a:b] = bytes(map(lut.get,line))
        if all(map(legal,x)):
            break
    x = tuple(map(bytes,x))
    assert tuple(cells) in indexed(x,index(x),lens,s,d)
    assert tuple(cells) in direct(x,lens,s,d)
    assert verify(x,x,t,alt,cells)
    j,a,_ = cells[0]
    y = list(map(bytearray,x))
    y[j][a]=lut['1']
    y = tuple(map(bytes,y))
    assert not verify(y,y,t,alt,cells)


def main():
    start = perf_counter()
    p,_ = data()
    q = raw()
    for i in range(24):
        test(p,i)
    idx = index(p)
    nums = Counter('same' if j==k else 'different' for (j,a),(k,b) in idx[0])
    print(nums,flush=True)
    stats = [Counter(),Counter()]
    hits = []
    cache = {}
    distcount = {}
    for one,bits in product(range(3),range(256)):
        t = spellings(one,bits,range(4))
        alt,s = other(one,bits,range(4))
        lens = tuple(map(len,t))
        stats[0]['rows']+=24*sum(comb(len(x)-1-sum(lens)+4,4) for x in p)
        if lens not in distcount:
            distcount[lens] = sum(min(len(x)-n for x,n in zip(xs,lens)) for xs in permutations(p,4))
        stats[1]['rows']+=distcount[lens]
        for d in (0,1):
            key = d,lens,tuple(s)
            if key not in cache:
                a = list(indexed(p,idx,lens,s,d))
                b = list(direct(q,lens,s,d))
                assert sorted(a)==sorted(b)
                cache[key] = a
            for cells in cache[key]:
                stats[d]['anchors']+=1
                if verify(p,q,t,alt,cells):
                    stats[d]['hits']+=1
                    hits.append((one,bits,d,cells))
        if bits==255:
            print(one,stats,flush=True)
    (OUT/'unpack.json').write_text(json.dumps(dict(stats=stats,ordered_pairs=nums,hits=hits,
                                                seconds=perf_counter()-start))+'\n')


if __name__=='__main__':
    main()
