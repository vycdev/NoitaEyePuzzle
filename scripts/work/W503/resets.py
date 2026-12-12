"""Count-only relaxations for independent start phases and different cut orders."""
from collections import Counter
from functools import lru_cache
from itertools import chain, combinations, permutations, product
import json
import time

import maze as m
from capacity import SETS, columns

ORDERS = list(permutations(range(4)))


def phase(row):
    return [row[i::4] for i in range(4)]


def losses(groups):
    # Direct comparison method, pool four independent histograms and drop the k peaks.
    freq = [sorted(Counter(x).values(),reverse=True) for x in groups]
    return [sum(sum(h[len(S):]) for h in freq) for S in SETS]


def pack(row):
    v = [0]*83
    for x in row:
        v[x] += 1
    return int.from_bytes(bytes(v),'little')


def layers(packed):
    # Sum per-frequency excess across the four components.
    out = [0]*len(SETS)
    for x in packed:
        hist = Counter(x.to_bytes(83,'little'))
        n = 0
        for t in range(max(hist),0,-1):
            n += hist[t]
            for j,S in enumerate(SETS):
                out[j] += max(0,n-len(S))
    return out


def shared(data,mode):
    assert max(Counter(chain.from_iterable(data)).values())<256
    if mode=='phase':
        base = [phase(row) for row in data]
        variants = [[g[t:]+g[:t] for t in range(4)] for g in base]
        options = ((0,)+tail for tail in product(range(4),repeat=len(data)-1))
    else:
        variants = [[columns(s,o) for o in ORDERS] for s in data]
        options = [(i,)*len(data) for i in range(24)]
    packed = [[[pack(g) for g in groups] for groups in menu] for menu in variants]
    low = [10**6]*3
    for conf in options:
        v = layers([sum(g) for g in zip(*(p[k] for p,k in zip(packed,conf)))])
        # Regenerate from the raw arrays, with phase offsets applied to indices
        # and without reusing the constructed columns.
        pools = [[] for _ in range(4)]
        for s,t in zip(data,conf):
            if mode=='phase':
                for i,x in enumerate(s):
                    pools[(i-t)%4].append(x)
            else:
                start = 0
                for j in ORDERS[t]:
                    size = len(s)//4 + (j<len(s)%4)
                    pools[j].extend(s[start:start+size])
                    start += size
        assert v==losses(pools)
        low = list(map(min,low,v))
    return low


@lru_cache(None)
def additive(row):
    out = []
    bins = Counter(row)
    for S in SETS:
        # Count all possible differences. No maximizing offset retained.
        keep = max(Counter((x-y)%83 for x in row for y in S).values())
        assert keep==max(sum(bins[(a+j)%83] for a in S) for j in range(83))
        if len(S) in (30,45):
            k = len(S)
            w = best = sum(bins[i] for i in range(k))
            for j in range(1,83):
                w += bins[(j+k-1)%83]-bins[j-1]
                best = max(best,w)
            assert keep==best
        out.append(len(row)-keep)
    return out


def charge(groups):
    return list(map(sum,zip(*(additive(tuple(g)) for g in groups))))


def panels(data):
    return [{'phase':charge(phase(row)),
             'column':list(map(min,zip(*(charge(columns(row,o)) for o in ORDERS))))}
            for row in data]


def controls():
    constant = [list(range(83))*4]*3
    for mode in ('phase','column'):
        assert shared(constant,mode)==[12*(83-len(S)) for S in SETS]
        assert panels(constant)[0][mode]==[4*(83-len(S)) for S in SETS]
    texts = list(m.verse())
    for i in (0,9):
        data = [[m.ABC.index(x) for x in p] for p in texts[i:i+3]]
        post,pre = [],[]
        for j,s in enumerate(data):
            slots = m.path(len(s),'DLLU')
            post.append([(s[x]+7*((k+j)%4))%83 for k,x in enumerate(slots)])
            pre.append([(s[x]+7*(x%4))%83 for x in slots])
        for rows,mode in [(pre,'column'),(post,'phase')]:
            assert shared(rows,mode)==[0]*3
            assert all(p[mode]==[0]*3 for p in panels(rows))


def main():
    start = time.perf_counter()
    controls()
    data = [row[2:] for row in m.inputs()]
    out = dict(additive=panels(data))
    for mode in ('phase','column'):
        out[mode] = {}
        for r in (2,3,9):
            bounds = [shared(sub,mode) for sub in combinations(data,r)]
            out[mode][r] = dict(min=list(map(min,zip(*bounds))),
                                zero=[v.count(0) for v in zip(*bounds)])
    out['seconds'] = time.perf_counter()-start
    print(out)
    (m.OUT/'resets.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
