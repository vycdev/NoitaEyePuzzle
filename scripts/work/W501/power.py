"""Binary optimal randomized sensitivity from panel signatures. No Eye input."""
import json, math
from bisect import bisect_left
from fractions import Fraction
from collections import Counter, defaultdict
from math import comb
from source import BOOK, Book, MASK, OUT, rng
from oracle import FULL, law
from itertools import product
from time import perf_counter

def signatures(book,arm,m):
    s,pos = book.streams[arm]
    hits = [j for j,c in enumerate(s) if c.isdigit()]
    tab = defaultdict(Counter)
    prefix = [0]
    for x,y in zip(hits,hits[1:]):
        prefix.append(prefix[-1]+(3<=y-x<=9))
    for start in pos:
        counts,bands = [],[]
        for l,r in m:
            a = bisect_left(hits,start+l)
            z = bisect_left(hits,start+r,a)
            counts.append(z-a)
            bands.append(prefix[z-1]-prefix[a] if z>a else 0)
        tab[tuple(counts)][tuple(bands)]+=1
    return tab

def panel(w,d,m,n):
    total = sum(min(sum(v.values()),sum(d[k].values())) for k,v in w.items())
    out = {'R':[],'D':[]}
    for k,v in w.items():
        a,b = sum(v.values()),sum(d[k].values())
        for y,z in v.items():
            p = Fraction(z,a)
            q = math.prod(Fraction(law(r-l,j)[t],comb(r-l,j)) for (l,r),j,t in zip(m,k,y))
            out['R'].append((Fraction(z,n),q/p))
            if b:
                out['D'].append((Fraction(min(a,b),total)*p,Fraction(d[k][y],b)/p))
    for table in out.values():
        assert sum(p for p,r in table)==1 and sum(p*r for p,r in table)<=1
    return total/n,out

def grouped(tab,scale):
    # Round log2(Q/P) down via exact integer comparisons.
    a = defaultdict(float)
    for p,r in tab:
        if not r:
            continue
        x,y = r.numerator**scale,r.denominator**scale
        k = x.bit_length()-y.bit_length()
        if (x<<max(-k,0)) < (y<<max(k,0)):
            k-=1
        a[k]+=float(p)
    return dict(a)

def bounds(tabs,scale=256,alpha=2/24):
    rows = sorted([grouped(x,scale) for x in tabs],key=len,reverse=True)
    dist = {0:1.}
    for row in rows:
        nxt = defaultdict(float)
        for k,w in row.items():
            for i,v in dist.items():
                nxt[i+k]+=w*v
        dist = nxt
    free = 1-math.fsum(dist.values())
    def solve(add):
        budget = alpha
        accepted = free
        for k in sorted(dist):
            cost = 2**((k+add)/scale)
            y = min(dist[k],budget/cost)
            accepted+=y
            budget-=cost*y
            if budget<=0:
                break
        return accepted
    return dict(lower=solve(len(tabs)),upper=solve(0),zero_cost=free,
                width=1/scale,states=len(dist))

def tiny():
    r = rng('tiny',0)
    for i in range(50):
        tabs = []
        for j in range(4):
            a = [r.randrange(1,10) for _ in range(4)]
            b = [r.randrange(10) for _ in range(4)]
            tabs.append([(Fraction(x,sum(a)),Fraction(y*sum(a),x*sum(b))) for x,y in zip(a,b)])
        states = sorted((math.prod(y for x,y in row),math.prod(x for x,y in row))
                        for row in product(*tabs))
        cost = Fraction(1,12)
        rate = 0
        for ratio,p in states:
            amt = p if not ratio else min(p,cost/ratio)
            rate+=amt
            cost-=amt*ratio
        z = bounds(tabs,32)
        assert z['lower']-1e-12<=rate<=z['upper']+1e-12

def run():
    tiny()
    res = {}
    for lang in BOOK:
        book = Book(lang)
        for frame,mask in zip(('A','full'),(MASK,FULL)):
            z = []
            for m in mask:
                z.append(panel(signatures(book,'W',m),signatures(book,'D',m),m,book.starts))
            for arm in 'RD':
                for i in [4,0]:
                    key = f'{lang}_{frame}_{arm}_{9-i}'
                    a = bounds([b[arm] for _,b in z[i:]])
                    if arm=='D':
                        a['overlap'] = [x for x,b in z[i:]]
                    res[key]=a
                    print(key,a,flush=True)
    (OUT/'power.json').write_text(json.dumps(res,indent=2)+'\n')

if __name__=='__main__':
    t = perf_counter()
    run()
    print('elapsed',perf_counter()-t)
