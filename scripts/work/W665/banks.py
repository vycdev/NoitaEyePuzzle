"""Follow-up B. W576 last-exit draws, one independently seeded bank per source."""
from bisect import bisect_right
from collections import Counter
import itertools
from math import fsum, prod
import sys
import time
import primary as p


def quads(x):
    return zip(x, x[1:], x[2:], x[3:])


def ratio(q, c, t):
    return c[q]+1, t[q[:3]]+26


def exact(x, c, t):
    u,v = zip(*(ratio(q,c,t) for q in quads(x)))
    return prod(u), prod(v)


def cmp(x, y, c, t):
    a,b = exact(x,c,t)
    d,e = exact(y,c,t)
    return (a*e > b*d) - (a*e < b*d)


def operating(book, n, score, c, t):
    # Sorting equal-score neighbours exactly is unnecessary if the tied
    # block is a single rational value. Verify this even at the boundary.
    counts = {}
    cutoff = None
    for name, runos in [('cal',range(17,25)), ('test',range(25,51))]:
        windows = []
        for rid in runos:
            seq = book[rid]
            s = [score(q) for q in quads(seq)]
            windows.extend((fsum(s[j:j+n-3]),rid,j) for j in range(len(seq)-n+1))
        if cutoff is None:
            v,r,k = sorted(windows)[len(windows)//20]
            cutoff = book[r][k:k+n]
            meta = dict(coord=[r,k], mean=v/(n-3))
        kept = 0
        for w,i,j in windows:
            if abs(w-v) < 1e-10:
                delta = cmp(book[i][j:j+n],cutoff,c,t)
                if name == 'cal':
                    assert delta == 0
                kept += delta >= 0
            else:
                kept += w > v
        counts[name] = [kept,len(windows)]
    return cutoff,v,dict(**meta,**counts)


def binomial_ci(k,n):
    # Invert lower-tail binomial probabilities by bisection. Equal tails.
    def upper(z):
        if z==n:
            return 1.
        lo,hi = 0.,1.
        for _ in range(54):
            m = (lo+hi)/2
            # Recur from mode by ratios to avoid underflow in individual powers.
            mode = int((n+1)*m)
            a = [0.]*(n+1)
            a[mode] = 1.
            for i in range(mode,0,-1):
                a[i-1] = a[i] * (i/(n+1-i)) * ((1-m)/m)
            for i in range(mode,n):
                a[i+1] = a[i] * ((n-i)/(i+1)) * (m/(1-m))
            if fsum(a[:z+1])/fsum(a) > .05/16:
                lo = m
            else:
                hi = m
        return hi
    return [1-upper(n-k), upper(k)]


def experiment(n):
    start_time = time.process_time()
    book = p.english()
    values,absent = p.model(book)
    c = Counter(q for i in range(1,17) for q in quads(book[i]))
    t = Counter()
    for q,freq in c.items():
        t[q[:3]] += freq
    def term(q):
        return values.get(q,values.get(q[:3],absent))
    cutoff,v,op = operating(book,n,term,c,t)
    totals = list(itertools.accumulate(len(book[k])-n+1 for k in range(25,51)))
    banks = []
    sizes = [1,16,256,1024]
    summary = {k:Counter() for k in sizes}
    pooled = Counter()
    for i in range(1024):
        if time.process_time()-start_time > 1800:
            raise TimeoutError('Incomplete length')
        pos = p.rng(f'bank-start-{n}',i).randrange(totals[-1])
        j = bisect_right(totals,pos)
        rid,k = j+25,pos-(totals[j-1] if j else 0)
        x = book[rid][k:k+n]
        gen = p.samples.EulerSampler(x)
        r = p.rng(f'bank-twins-{n}',i)
        true = fsum(map(term,quads(x)))
        winner = None
        row = Counter()
        for b in range(1,1025):
            y = bytes(gen.draw(r,verify=False))
            s = fsum(map(term,quads(y)))
            dc = cmp(y,cutoff,c,t) if abs(s-v)<1e-10 else (1 if s>v else -1)
            dx = cmp(y,x,c,t) if abs(s-true)<1e-10 else (1 if s>true else -1)
            row['pass'] += dc>=0
            row['equal'] += dx==0
            row['better'] += dx>0
            row['same'] += y==x
            if (winner is None or s-best>1e-10 or
                    (abs(s-best)<=1e-10 and cmp(y,winner,c,t)>0)):
                best,winner,idx,wx,wc = s,y,b,dx,dc
            if b in sizes:
                a = summary[b]
                a['at_least'] += wx>=0
                a['equal'] += wx==0
                a['better'] += wx>0
                a['same'] += winner==x
                a['pass'] += wc>=0
                a['changed_at_least'] += row['better']+row['equal']>row['same']
        assert cmp(winner,x,c,t)==wx and cmp(winner,cutoff,c,t)==wc
        assert gen.bigrams==Counter(zip(winner,winner[1:]))
        pooled.update(row)
        banks.append([rid,k,idx,winner.hex(),true,best,wx,wc,dict(row)])
        if (i+1)%256==0:
            print(n,i+1,round(time.process_time()-start_time,2),flush=True)
    stats = {m:binomial_ci(summary[1024][m],1024) for m in ['at_least','pass']}
    path = p.BULK/f'bank{n}.json'
    p.save(path,banks)
    result = dict(operating=op,prefixes=summary,pooled=pooled,ci=stats,
                  sha256=p.digest(path),size=path.stat().st_size)
    p.save(p.OUT/f'bank{n}.json',result)
    print(n, result, 'CPU', time.process_time()-start_time,flush=True)


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        experiment(int(arg))
