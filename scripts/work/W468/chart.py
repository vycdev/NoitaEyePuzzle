"""Common-chart necessary condition for all W468 phase routes."""
from functools import lru_cache
from itertools import product, combinations
import json
from time import perf_counter
from phases import ORDERS, schedules, spans
from trial import OUT, KEYS, DIGITS, TEXTS, CHART, panels


TRIPLES = list(combinations(range(9),3))
BITS = {xyz:1<<v for v,xyz in enumerate(DIGITS)}


@lru_cache(maxsize=60000)
def support(segment,offsets,order):
    n = len(segment)
    raw = [(x-y)%125 for x,y in zip(segment,offsets)]
    stream = [DIGITS[v][d] for v in raw for d in order]
    mask = sum(BITS[t] for t in set(zip(stream[:n],stream[n:2*n],stream[2*n:])))
    # Replay by linear address over the original ciphertext, compress into an
    # integer set without consulting the unpacked stream or digit table.
    checks = set()
    for c in range(n):
        v = 0
        for j in (c,c+n,c+n+n):
            i = j//3
            x = (segment[i]-offsets[i])%125
            v = v*5 + x//(25,5,1)[order[j%3]]%5
        checks.add(v)
    assert sum(1<<t for t in checks)==mask
    return mask


def evaluate(packet,geometry,word,order):
    masks = []
    for row,g in zip(packet,geometry):
        val = 0
        for start,n,phase in g:
            val |= support(row[start:start+n],(word+word)[phase:phase+n],order)
        masks.append(val)
    return masks


def planted(k,sizes):
    w = len(KEYS[k])
    word = list(schedules(k))[-1]
    order = ORDERS[4]
    geometry = [list(spans(size,'pair',w-1,'body',w)) for size in sizes]
    packet = []
    for p,g in enumerate(geometry):
        text = TEXTS[p%2]*2
        row = []
        for start,n,phase in g:
            digits = [DIGITS[(CHART.index(v)*37+19)%125] for v in text[start:start+n]]
            stream = [v for lane in zip(*digits) for v in lane]
            for j in range(n):
                y = sum(stream[j*3+r]*5**(2-order[r]) for r in range(3))
                row.append((y+word[(phase+j)%w])%125)
        packet.append(tuple(row))
    masks = evaluate(packet,geometry,word,order)
    union = 0
    for p,mask in enumerate(masks):
        union |= mask
        assert mask==sum(1<<v for v in {(CHART.index(c)*37+19)%125 for c in (TEXTS[p%2]*2)[:sum(sizes[p])]})
    assert bin(union).count('1')<=83


def main():
    start = perf_counter()
    rows,sizes = panels()
    packet = [tuple(row[2:]) for row in rows]
    result = {}
    for k in KEYS:
        planted(k,sizes)
        w = len(KEYS[k])
        for scope in ['body','pair']:
            totals = [0]*126
            triples = [0]*126
            routes = 0
            for first in range(1,w+1):
                for clock,weight in ([('block',1),('span',2)] if scope=='body' else [('block',1),('span',1),('body',1)]):
                    g = [list(spans(s,scope,first,clock,w)) for s in sizes]
                    for word,order in product(schedules(k),ORDERS):
                        masks = evaluate(packet,g,word,order)
                        union = 0
                        for mask in masks:
                            union |= mask
                        totals[bin(union).count('1')] += weight
                        for a,b,c in TRIPLES:
                            triples[bin(masks[a]|masks[b]|masks[c]).count('1')] += weight
                        routes += weight
            assert sum(totals)==routes==w*3*6*(8*w+1) and sum(triples)==84*routes
            result[k+' '+scope] = dict(routes=routes,totals=totals,triples=triples)
            print(k,scope,routes,next(i for i,v in enumerate(totals) if v),
                  next(i for i,v in enumerate(triples) if v),sum(triples[:84]),support.cache_info(),flush=True)
    seconds = perf_counter()-start
    print(seconds)
    (OUT/'chart.json').write_text(json.dumps(dict(seconds=seconds,cases=result))+'\n')


if __name__=='__main__':
    main()
