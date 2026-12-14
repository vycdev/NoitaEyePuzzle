"""Audit full length sweep by sequential doubleton tracking and interval sums."""
from collections import Counter
import itertools as it
import json
from math import prod
from time import monotonic
from lengths import CUT, three
from screen657 import OUT, Test


def track(pool,widths,seams):
    ends = set(it.chain.from_iterable(seams))
    labels = sorted(v for v in pool if v in ends or pool[v]==2)
    anon = sum(v not in labels for v in pool)
    pairs = list(it.combinations(range(3),2))
    # -1 is spent, 0 untouched, 1..3 the first span of a double.
    layer = {((0,)*len(labels),anon,-1,(0,0,0)):1}
    for j,(w,(left,right)) in enumerate(zip(widths,seams)):
        for t in range(w):
            nxt = Counter()
            for (s,m,last,shared),n in layer.items():
                if m:
                    nxt[s,m-1,-1,shared] += n*m
                for i,v in enumerate(labels):
                    if s[i]<0 or (t and last==i) or (not t and left==v) or (t==w-1 and v==right):
                        continue
                    u = list(s)
                    h = list(shared)
                    if s[i]>0 and s[i]!=j+1:
                        h[pairs.index((s[i]-1,j))] += 1
                    u[i] = j+1 if s[i]==0 and pool[v]==2 else -1
                    nxt[tuple(u),m,i,tuple(h)] += n
            layer = nxt
    hist = Counter()
    for (s,m,_,h),n in layer.items():
        assert m==0 and set(s)=={-1}
        hist[tuple(sum(v*v for v,(i,j) in zip(h,pairs) if min(widths[i],widths[j])>=cut)
                   for cut in CUT)] += n
    return hist


def main():
    start = monotonic()
    t = Test()
    exact = json.loads((OUT/'exact.json').read_text())
    old = json.loads((OUT/'lengths.json').read_text())
    front = [exact[p]['hist'] for p in ['E3','E1','E4']]
    prefix = Counter()
    for (x,a),(y,b),(z,c) in it.product(*(h.items() for h in front)):
        prefix[int(x),int(x)+int(y),int(x)+int(y)+int(z)] += a*b*c
    small = []
    for p in ['W1','E2','W4']:
        x = t.body[p]
        runs = t.runs[p]
        widths = [b-a for a,b in runs]
        seams = [(x[a-1],x[b] if b<len(x) else None) for a,b in runs]
        pool = Counter(x[i] for i in t.free[p])
        h = track(pool,widths,seams)
        assert h=={tuple(it.accumulate(k)):n for k,n in three(pool,widths,seams).items()}
        small.append(h)
    small.append({(0,0,0,0)+(int(k),)*4:n for k,n in exact['E5']['hist'].items()})
    suffix = Counter()
    for choice in it.product(*(h.items() for h in small)):
        suffix[tuple(map(sum,zip(*(v[3:] for v,n in choice))))] += prod(n for v,n in choice)
    den = sum(prefix.values())*sum(suffix.values())
    assert den==old['den']
    central = []
    # The observed minimum belongs to E3. Compare exact fractions, keeping
    # only points strictly above that minimum in BOTH tails.
    numer = sum(n for k,n in front[0].items() if int(k)<=81)
    denom = sum(front[0].values())
    for j,w in enumerate(CUT):
        a,b = Counter(),Counter()
        for v,n in prefix.items():
            a[v[min(j,2)]] += n
        for u,n in suffix.items():
            b[u[j-3] if j>=3 else 0] += n
        h = Counter()
        for x,m in a.items():
            for y,n in b.items():
                h[x+y] += m*n
        interval = []
        lower = 0
        for v,n in sorted(h.items()):
            if min(lower+n,den-lower)*denom>numer*den:
                interval.append(v)
            lower += n
        assert lower==den
        central.append((min(interval),max(interval)))
    good = Counter()
    for triple,n in prefix.items():
        if all(a<=v<=b for v,(a,b) in zip(triple,central)):
            good[triple[-1]] += n
    cdf = list(it.accumulate((good[k] for k in range(max(good)+1)),initial=0))
    def below(k):
        return cdf[min(max(k,0),len(cdf)-1)]
    survive = 0
    for extra,n in suffix.items():
        lo = max(a-u for (a,b),u in zip(central[3:],extra))
        hi = min(b-u for (a,b),u in zip(central[3:],extra))
        if hi>=lo:
            survive += n*(below(hi+1)-below(lo))
    assert den-survive==old['exact_count']
    out = dict(prefix=len(prefix),suffix=len(suffix),central=central,match=True,
               adjusted=(den-survive)/den,seconds=monotonic()-start)
    print(out)
    (OUT/'length_audit.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
