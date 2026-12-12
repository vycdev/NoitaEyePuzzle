"""Finite source opportunities. Independent scans via offsets and endpoint intervals."""
import json
from bisect import bisect_left
from collections import Counter
from check import expected
from source import BOOK, Book, MASK, OUT, rng
from oracle import FULL, POST
from itertools import product
from time import perf_counter

def combine(parts):
    a = Counter({(0,0):1})
    for b in parts:
        z = Counter()
        for (x,y),p in a.items():
            for (u,v),q in b.items():
                z[x+u,y+v]+=p*q
        a = z
    return a

def mini():
    rng0 = rng('mini',0)
    for i in range(100):
        parts = [[(rng0.randrange(5),rng0.randrange(4)) for _ in range(3)] for j in range(5)]
        assert combine(map(Counter,parts))==Counter(tuple(map(sum,zip(*x))) for x in product(*parts))

def intervals(hits,offsets,l,r):
    # Number of word starts s with s+l<=x<y<s+r. No other hits between.
    g = b = 0
    for x,y in zip(hits,hits[1:]):
        if y-x>=r-l:
            continue
        m = bisect_left(offsets,x-l+1)-bisect_left(offsets,y-r+1)
        g+=m
        if 3<=y-x<=9:
            b+=m
    return g,b

def scan(book,arm):
    s,pos = book.streams[arm]
    hits = [j for j,c in enumerate(s) if c.isdigit()]
    ids = [int(s[j]) for j in hits]
    bysign = [[x for x,c in zip(hits,ids) if c==a] for a in range(6)]
    n = book.starts
    out = {}
    for frame,mask in zip(('A','post','full'),(MASK,POST,FULL)):
        panels = []
        seedstats = [[] for _ in range(6)]
        totals = []
        for j,runs in enumerate(mask):
            stats = Counter()
            h = [Counter() for _ in range(6)]
            e = Counter()
            check_seed = j<4 and arm=='W'
            for start in pos:
                g = b = 0
                sg = [0]*6
                for l,r in runs:
                    a = bisect_left(hits,start+l)
                    z = bisect_left(hits,start+r,a)
                    k = z-a
                    e[r-l,k]+=1
                    if k>=2:
                        g+=k-1
                        b+=sum(3<=hits[t]-hits[t-1]<=9 for t in range(a+1,z))
                        if check_seed:
                            seen = 0
                            for c in ids[a:z]:
                                if seen&(1<<c):
                                    sg[c]+=1
                                seen|=1<<c
                stats[g,b]+=1
                if check_seed:
                    for c in range(6):
                        h[c][g,sg[c]]+=1
            g,b = [sum(x[t]*v for x,v in stats.items()) for t in range(2)]
            assert (g,b)==tuple(map(sum,zip(*(intervals(hits,pos,l,r) for l,r in runs))))
            if check_seed:
                for c in range(6):
                    assert sum(y*v for (x,y),v in h[c].items())==sum(
                        intervals(bysign[c],pos,l,r)[0] for l,r in runs)
                    seedstats[c].append(h[c])
            panels.append(stats)
            totals.append([g/n,b/n,float(sum(expected(*x)*v for x,v in e.items())/n)])
        train,test = combine(panels[:4]),combine(panels[4:])
        assert sum(train.values())==n**4 and sum(test.values())==n**5
        a = sum(p for (g,b),p in train.items() if g>=6)
        b = sum(p for (g,b),p in test.items() if g>=10)
        d = sum(p for (g,b),p in test.items() if g>=10 and b)
        z = dict(starts=n,held=list(map(sum,zip(*totals[4:]))),all=list(map(sum,zip(*totals))),
                 train=a/n**4,test=b/n**5,both=a*b/n**9,band_bound=a*d/n**9,
                 numerator=a*b,denominator=n**9)
        if arm=='W':
            possible = [sum(p for (g,k),p in combine(h).items() if g>=6 and k>=6) for h in seedstats]
            z.update(seed=[p/n**4 for p in possible],seed_bound=min(a,sum(possible))*d/n**9)
        out[frame]=z
        print(book.lang,arm,frame,z,flush=True)
    return out

if __name__=='__main__':
    mini()
    t = perf_counter()
    res = {}
    for lang in BOOK:
        book = Book(lang)
        for arm in 'WD':
            res[lang+arm] = scan(book,arm)
    (OUT/'census.json').write_text(json.dumps(res,indent=2)+'\n')
    print('elapsed',perf_counter()-t)
