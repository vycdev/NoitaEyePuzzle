"""Noun-independent necessary repetitions with variable gap."""
from collections import defaultdict, Counter
from itertools import combinations
import json
from time import perf_counter
from list_test import data,OUT,legal,rng
from replay import raw


def lags(p,d):
    f = b = 0
    pairs = []
    for j,x in enumerate(p):
        for s in range(1,len(x)-d-1):
            f += x[s]==x[s+d]
            b += x[s+1]==x[s+d+1]
            if x[s:s+2]==x[s+d:s+d+2]:
                pairs.append((j,s))
    return dict(first=f,second=b,both=pairs)


def altlags(p,d):
    a = b = 0
    joined = []
    for j,x in enumerate(p):
        pos = defaultdict(set)
        for i,k in enumerate(x[1:],1):
            pos[k].add(i)
        eq = set().union(*(v & {s-d for s in v} for v in pos.values()))
        a += len(eq-{len(x)-1-d})
        b += len(eq-{1})
        joined.extend((j,s) for s in sorted(eq & {s-1 for s in eq}))
    return dict(first=a,second=b,both=joined)


def candidates(p,bound,level):
    # row: panel, N, article, gap, preceding rank, start, stop
    short,long = defaultdict(list),defaultdict(list)
    for j,x in enumerate(p):
        for n in range(2,len(x)):
            for gap in range(bound+1):
                for base,index in [(1,short),(4,long)]:
                    a = n+base+gap
                    if a>=len(x):
                        continue
                    stop = a+(3 if level==3 else 1)
                    if stop>len(x):
                        continue
                    if level==3 and base==4 and x[n+2]!=x[a+2]:
                        continue
                    key = (x[n],x[a:stop])
                    index[key].append((j,n,a,gap,x[n-1],n-1,stop))
    return short,long


def ok(rows):
    return all(j!=k or b<=c or d<=a for (j,_,_,_,_,a,b),(k,_,_,_,_,c,d) in combinations(rows,2))


def solve(p,bound,level):
    s,l = candidates(p,bound,level)
    counts = Counter()
    witness = None
    for key,short in s.items():
        counts['short_max'] = max(counts['short_max'],len(short))
        if len(short)<3:
            continue
        counts['three']+=1
        if key not in l:
            continue
        counts['long']+=1
        for triple in combinations(short,3):
            if level>=1 and len({r[4] for r in triple})==3:
                continue
            if not ok(triple):
                continue
            for last in l[key]:
                if ok(triple+(last,)):
                    counts['sets']+=1
                    if witness is None:
                        witness = triple+(last,)
    return dict(counts=counts,witness=witness)


def alternate(p,bound,level):
    # Anchor on occurrences of the same N. For each, map possible
    # article strings to bit masks of covered physical cells.
    anchors = defaultdict(list)
    for j,x in enumerate(p):
        for n in range(2,len(x)):
            a,b = {},{}
            for h in range(n+1,min(n+5+bound,len(x))):
                width = 3 if level==3 else 1
                chars = tuple(x[h:h+width])
                if len(chars)<width:
                    continue
                mask = ((1<<(h+width-n+1))-1)<<(160*j+n-1)
                if h-n<=bound+1:
                    a.setdefault(chars,[]).append(mask)
                if h-n>=4 and (level<3 or x[n+2]==chars[-1]):
                    b.setdefault(chars,[]).append(mask)
            anchors[x[n]].append((x[n-1],a,b))
    total = 0
    for group in anchors.values():
        for (_,a,_),(_,b,_),(_,c,_) in combinations(group,3):
            common = a.keys() & b.keys() & c.keys()
            if not common:
                continue
            if level and len({r[0] for r in group if r[1] is a or r[1] is b or r[1] is c})>2:
                continue
            for article in common:
                for u in a[article]:
                    for v in b[article]:
                        if u&v:
                            continue
                        for w in c[article]:
                            if w&(u|v):
                                continue
                            for _,_,d in group:
                                for z in d.get(article,()):
                                    total += not (z&(u|v|w))
    return total


def main():
    start = perf_counter()
    p,_ = data()
    q = raw()
    results = {}
    for d in range(2,24):
        assert lags(p,d)==altlags(q,d)
        results[d] = lags(p,d)
        print(d,results[d])
        for s in [1,len(p[0])-2-d]:
            x = bytearray(p[0])
            x[s+d:s+d+2] = x[s:s+2]
            assert (0,s) in lags([x],d)['both'] and lags([x],d)==altlags([x],d)
    for i in range(24):
        gap = i%13
        g = rng('core',i)
        x = list(map(bytearray,p))
        for j,prep in enumerate(['IN','IN','ON','UNDER']):
            t = prep+'?'*gap+'THE'
            a = g.randint(1,len(x[j])-len(t))
            for k,c in enumerate(t):
                if c!='?':
                    x[j][a+k] = ord(c)-65
        z = tuple(map(bytes,x))
        assert solve(z,gap,3)['witness'] and alternate(z,gap,3)>0
    grid = []
    for level in [0,1,3]:
        for bound in range(13):
            r = solve(p,bound,level)
            assert alternate(q,bound,level)==r['counts']['sets']
            print(level,bound,r,flush=True)
            grid.append(dict(level=level,bound=bound,**r))
            if r['witness'] and bound>=1:
                break
    (OUT/'core.json').write_text(json.dumps(dict(lags=results,grid=grid,seconds=perf_counter()-start),indent=1)+'\n')

if __name__=='__main__':
    main()
