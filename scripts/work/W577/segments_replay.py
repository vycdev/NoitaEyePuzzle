"""Recount via physical spans and recursive word compositions."""
import json
from itertools import product,groupby
from collections import defaultdict, Counter
from time import perf_counter
from scan import WORDS,OUT,rng,text,shuffled,code
from replay import raw,pairset


def cuts(w):
    if not w:
        yield ()
    for k in range(1,len(w)+1):
        for rest in cuts(w[k:]):
            yield (w[:k],)+rest


def render(pieces,mode,sp):
    words = [tuple(s.upper() if not mode or not i else s.lower()
             for i,s in enumerate(word)) for word in pieces]
    sequence = []
    for word in words:
        if sequence and sp:
            sequence.append(' ')
        sequence.extend(word)
    return [(v,i&1) for v,g in groupby(sequence) for i in range(len(list(g)))]


def patterns(y,shared=True):
    table = Counter()
    for j,x in enumerate(y):
        book = {(i,n):code(x[i:i+n]) for n in range(4,26) for i in range(1,len(x)-n+1)}
        for n in range(4,26):
            for m in range(4,26):
                if shared and abs(n-m) not in (0,3):
                    continue
                for gap in (0,1):
                    for i in range(1,len(x)-n-gap-m+1):
                        table[book[i,n],book[i+n+gap,m]] += 1
                if j+1<len(y) and n<len(x) and m<len(y[j+1]):
                    table[book[len(x)-n,n],code(y[j+1][1:m+1])] += 1
    return table


def replay(table,words):
    seen = defaultdict(set)
    totals = [[0,0,0,0,0,-1] for _ in range(9)]
    dist = Counter()
    nsets = 0
    best = None
    available = {s for pair in table for s in pair}
    for pieces in product(*(cuts(w) for w in words)):
        n = sum(map(len,pieces))
        w = max(len(p) for word in pieces for p in word)
        nsets += 1
        for mode in range(2):
            # Spacing changes a run only on a matching word boundary.
            a = render(pieces,mode,0)
            b = render(pieces,mode,1)
            codes = [code(a),code(b)]
            if not any(z in available for z in codes):
                continue
            for sa,sb in product(range(2),repeat=2):
                k = codes[sa],codes[sb]
                if not table[k]:
                    continue
                freq = [Counter(v for v in (a,b)[s] if v[0]!=' ') for s in (sa,sb)]
                rep = n-max(map(len,freq))
                multi = all(any(len(v[0])>1 and count>1 for v,count in f.items()) for f in freq)
                for width in (0,w):
                    if k not in seen[width]:
                        totals[width][1] += table[k]
                        seen[width].add(k)
                    t = totals[width]
                    t[0] += table[k]
                    if rep:
                        t[2] += table[k]
                    if multi:
                        t[3] += table[k]
                    t[4] = max(t[4],n)
                    t[5] = max(t[5],rep)
                dist[mode,sa,sb,n,rep] += table[k]
                if best is None or (rep,n) > best[:2]:
                    best = (rep,n,pieces,mode,sa,sb)
    assert nsets==262144
    return sum(totals,[]),[list(k)+[v] for k,v in sorted(dist.items())],best


def plants():
    for r,(mode,a,b,style) in enumerate(product(range(2),range(2),range(2),range(3))):
        pieces = [('L','EA','R','N'),('TH','E','I','R'),('L','A','N','G','UA','G','E'),('W','E','L','L')]
        if style==1:
            pieces = [tuple(w) for w in WORDS]
        if style==2:
            pieces[2] = ('L','AN','GU','A','G','E')
        t,u = [render(pieces,mode,s) for s in (a,b)]
        z,v = code(t),bytes(c+32 for c in code(u))
        assert pairset(t)==pairset(z) and pairset(u)==pairset(v)
        damaged = bytearray(z)
        damaged[next(j for i,j in pairset(t))] = 81
        def packet(x):
            if style==2:
                return [bytes([82])+x,bytes([82])+v]
            return [bytes([82])+x+bytes([80])*style+v]
        k = z,code(v)
        assert patterns(packet(z))[k] and not patterns(packet(bytes(damaged)))[k]


def main():
    start = perf_counter()
    plants()
    y = raw()
    table = patterns(y)
    actual,dist,best = replay(table,WORDS)
    print(actual,best,flush=True)
    sample = {}
    for kind in ('N1','text'):
        g = rng(kind,0)
        sample[kind] = replay(patterns(shuffled(y,g)),WORDS)[0] if kind=='N1' else replay(table,text(g))[0]
        print(kind,sample[kind],flush=True)
    result = dict(eye=actual,sample=sample,dist=dist,best=best,seconds=perf_counter()-start)
    (OUT/'segments_replay.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    main()
