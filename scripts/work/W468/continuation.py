"""Common-chart necessary bound for pairs plus prefixes. No naming of triples."""
from itertools import combinations
from functools import lru_cache
import json
from time import perf_counter
from collections import Counter
from trial import OUT, KEYS, DIGITS, CHART, TEXTS, panels
from scalar import schedules
from phases import ORDERS
from chart import BITS


@lru_cache(None)
def scatter(k,n,sort):
    occupied = list(range(n))
    if sort:
        occupied.sort(key=KEYS[k].__getitem__)
    return [occupied.index(j) for j in range(n)]


def geometry(counts,first,mode,w):
    out = []
    pos = 0
    for span in counts:
        for i in [0]+list(range(first,span,w)):
            size = min(span-i,w if i else first)
            out.append((pos+i,size,(0,i,pos+i)[mode]%w))
        pos += span
    return out


def series(row,g,word,order,k,sort):
    # Direct division, then address rank digits by inverse stable column rank.
    seq = []
    w = len(word)
    for start,n,phase in g:
        for col in range(n):
            if sort:
                key = KEYS[k][:n]
                rank = sum((key[i],i)<(key[col],col) for i in range(n))
            else:
                rank = col
            triple = []
            for t in (rank,rank+n,rank+2*n):
                j,r = divmod(t,3)
                triple.append((row[start+j]-word[(phase+j)%w])%125//5**(2-order[r])%5)
            seq.append(tuple(triple))
    return seq


def prefix(base,blocks,k,sort):
    length = 0
    for block in blocks:
        for c in scatter(k,len(block),sort):
            base |= BITS[block[c]]
            if bin(base).count('1')>83:
                return length
            length += 1
    return length


def inspect(rows,gs,k,word,order,blocks,masks,hist,weight):
    def direct(i,sort):
        return series(rows[i],gs[i],word,order,k,sort)
    @lru_cache(None)
    def independently(i,sort):
        return direct(i,sort)
    hits = 0
    for a,b in combinations(range(9),2):
        base = masks[a]|masks[b]
        if bin(base).count('1')>83:
            continue
        hits += weight
        pool = set(independently(a,False)+independently(b,False))
        assert base==sum(BITS[v] for v in pool)
        for i in range(9):
            if i in (a,b):
                continue
            for sort in (False,True):
                n = prefix(base,blocks[i],k,sort)
                seen = pool.copy()
                for j,v in enumerate(independently(i,sort)):
                    seen.add(v)
                    if len(seen)>83:
                        assert j==n
                        break
                else:
                    assert n==len(rows[i])
                hist[sort][n] += weight
    independently.cache_clear()
    return hits


def controls(k):
    w = len(KEYS[k])
    word = [ord(c)-65 for c in KEYS[k]]
    rows,blocks,masks,gs = [],[],[],[]
    for i in range(9):
        x = [DIGITS[(CHART.index(c)*47+17)%125] for c in TEXTS[i%2][:w]]
        masks.append(sum(BITS[v] for v in set(x)))
        stream = [d for lane in zip(*x) for d in lane]
        rows.append([(25*stream[3*j]+5*stream[3*j+1]+stream[3*j+2]+t)%125 for j,t in enumerate(word)])
        gs.append([(0,w,0)])
        blocks.append([x])
    hist = [Counter(),Counter()]
    assert inspect(rows,gs,k,word,ORDERS[0],blocks,masks,hist,1)==36
    assert all(v[w]==252 for v in hist)


def main():
    start = perf_counter()
    full,sizes = panels()
    rows = [r[2:] for r in full]
    result = {}
    for k in KEYS:
        controls(k)
        w = len(KEYS[k])
        for scope in ['body','pair']:
            hist = [Counter(),Counter()]
            hits = routes = 0
            sanity = [0]*126
            for first in range(1,w+1):
                for mode in range(2 if scope=='body' else 3):
                    weight = 2 if scope=='body' and mode==1 else 1
                    gs = [geometry(ns if scope=='pair' else [sum(ns)],first,mode,w) for ns in sizes]
                    for word in schedules(KEYS[k]):
                        expanded = [[ [DIGITS[(v-t)%125] for v,t in zip(row[a:a+n],(word+word)[p:p+n])]
                                      for a,n,p in g] for row,g in zip(rows,gs)]
                        for order in ORDERS:
                            blocks,masks = [],[]
                            union = 0
                            for parts in expanded:
                                by_block = []
                                seen = set()
                                for part in parts:
                                    n = len(part)
                                    flat = [d[r] for d in part for r in order]
                                    triples = list(zip(flat,flat[n:],flat[2*n:]))
                                    seen.update(triples)
                                    by_block.append(triples)
                                blocks.append(by_block)
                                mask = sum(BITS[v] for v in seen)
                                masks.append(mask)
                                union |= mask
                            sanity[bin(union).count('1')] += weight
                            hits += inspect(rows,gs,k,word,order,blocks,masks,hist,weight)
                            routes += weight
            assert routes==w*3*6*(8*w+1)
            assert all(sum(x.values())==hits*7 for x in hist)
            print(k,scope,routes,hits,[max(x,default=-1) for x in hist],flush=True)
            result[k+' '+scope] = dict(routes=routes,hits=hits,hist=hist,totals=sanity)
    seconds = perf_counter()-start
    print(seconds)
    (OUT/'continuation.json').write_text(json.dumps(dict(seconds=seconds,cases=result))+'\n')


if __name__=='__main__':
    main()
