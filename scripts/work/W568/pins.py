"""Stratified importance sampling via uniform completions of marked matches."""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from itertools import accumulate, combinations, permutations, product
from math import comb, exp, factorial, lgamma, log, log1p, perm, prod
from time import perf_counter
from screen import load, seed, write
from support import independent

TYPES = [(0,1),(0,2),(1,2),(0,1,2)]


def patterns(p,t,n):
    k = p-3*t
    if 0<=k<=n-t:
        for i in range(k+1):
            for j in range(k+1-i):
                yield (i,j,k-i-j,t)


class Pins:
    def __init__(self,w,g,free,ts):
        self.rows = [w[i] for i in g]
        self.slots = [free[i] for i in g]
        self.ts = ts
        self.bags = [Counter(a[u] for u in idx) for a,idx in zip(self.rows,self.slots)]
        self.deck = []
        for legs in TYPES:
            # One entry per choice of a particular copy on each leg.
            deck = []
            for x in sorted(set.intersection(*(set(self.bags[i]) for i in legs))):
                for copies in product(*(range(self.bags[i][x]) for i in legs)):
                    deck.append((x,tuple(zip(legs,copies))))
            self.deck.append(deck)
        self.total = prod(factorial(len(idx)) for idx in self.slots)

    def weight(self,counts):
        sizes = [len(idx)-sum(k for legs,k in zip(TYPES,counts) if j in legs)
                 for j,idx in enumerate(self.slots)]
        if min(sizes)<0:
            return 0
        places = perm(len(self.ts),sum(counts))//prod(map(factorial,counts))
        return places*prod(factorial(n) for n in sizes)*prod(len(d)**k for d,k in zip(self.deck,counts))

    def complete(self,counts,rng):
        locs = iter(rng.sample(self.ts,sum(counts)))
        used = set()
        pins = [{} for _ in self.rows]
        plan = {}
        for j,k in enumerate(counts):
            for _ in range(k):
                u = next(locs)
                x,selected = rng.choice(self.deck[j])
                for i,copy in selected:
                    mark = (i,x,copy)
                    if mark in used:
                        return 'reuse'
                    used.add(mark)
                    pins[i][u] = x
                plan[u] = 3 if j==3 else 1
        rows = [a.copy() for a in self.rows]
        for a,pinned,bag,idx in zip(rows,pins,self.bags,self.slots):
            rest = bag.copy()
            rest.subtract(pinned.values())
            vals = list(rest.elements())
            rng.shuffle(vals)
            for s in idx:
                a[s] = pinned[s] if s in pinned else vals.pop()
        a,b,c = rows
        for u in self.ts:
            v = (a[u]==b[u])+(a[u]==c[u])+(b[u]==c[u])
            if v!=plan.get(u,0):
                return 'extra'
        if any(any(map(int.__eq__,a,a[1:])) for a in rows):
            return 'illegal'
        return 'accept'


def mixture(ab,p,t,both):
    a,b = ab
    options = []
    for r in range(p+1):
        for u in range(t+1):
            if both!=bool(u and t-u):
                continue
            for ca,cb in product(patterns(r,u,len(a.ts)),patterns(p-r,t-u,len(b.ts))):
                weight = a.weight(ca)*b.weight(cb)
                if weight:
                    options.append((ca,cb,weight))
    return options


def interval(k,n,alpha):
    # Equal-tailed Clopper-Pearson. Evaluate the left binomial tail in log scale.
    def upper(x):
        if x==n:
            return 1.
        lo,hi = x/n,1.
        constant = lgamma(n+1)-lgamma(x+1)-lgamma(n-x+1)
        for _ in range(52):
            p = (lo+hi)/2
            term = exp(constant+x*log(p)+(n-x)*log1p(-p))
            total = term
            i = x
            while i and term>1e-18:
                term *= i/(n-i+1)*(1-p)/p
                total += term
                i -= 1
            if total>alpha/2:
                lo = p
            else:
                hi = p
        return hi
    return 1-upper(n-k),upper(k)


def simulate(ab,p,t,both,n,arm):
    options = mixture(ab,p,t,both)
    cum = list(accumulate(w for _,_,w in options))
    weight = Fraction(cum[-1],ab[0].total*ab[1].total)
    rng = seed(arm,0)
    counts = Counter()
    for _ in range(n):
        ca,cb,_ = options[bisect_right(cum,rng.randrange(cum[-1]))]
        ea = ab[0].complete(ca,rng)
        if ea in ('reuse','extra'):
            counts[ea]+=1
            continue
        eb = ab[1].complete(cb,rng)
        if eb in ('reuse','extra'):
            counts[eb]+=1
        elif 'illegal' in (ea,eb):
            counts['illegal']+=1
        else:
            counts['accept']+=1
    lo,hi = interval(counts['accept'],n,.01/4)
    return dict(arm=arm,types=len(options),weight=str(weight),counts=counts,n=n,
                unrestricted=float(weight*(counts['accept']+counts['illegal'])/n),
                mass=float(weight*counts['accept']/n),bounds=[float(weight)*lo,float(weight)*hi])


def tiny():
    # Exhaustive labeled completions: each observed pattern has exactly one pin plan.
    rows = [[0,1,2,1,3],[2,1,3,2,0],[1,0,2,3,0]]
    free = [[1,2,3]]*3
    a = Pins(rows,range(3),free,[1,2])
    seen = Counter()
    for perms in product(permutations(range(3)),repeat=3):
        w = [[r[0]]+[r[t+1] for t in s]+[r[4]] for r,s in zip(rows,perms)]
        if any(any(map(int.__eq__,x,x[1:])) for x in w):
            continue
        masks = []
        for u in a.ts:
            mask = [i for i,legs in enumerate(TYPES) if len({w[j][u] for j in legs})==1]
            if mask:
                masks.append(max(mask))
        seen[tuple(masks.count(j) for j in range(4))]+=1
    check = Counter()
    for counts in product(range(3),repeat=4):
        if sum(counts)>2:
            continue
        types = [j for j,k in enumerate(counts) for _ in range(k)]
        # Canonical ordering for pins of the same type.
        trials = 0
        for locs in permutations(a.ts,len(types)):
            if any(j==k and u>v for j,k,u,v in zip(types,types[1:],locs,locs[1:])):
                continue
            for sel in product(*(a.deck[j] for j in types)):
                used = [(i,x,c) for x,pairs in sel for i,c in pairs]
                trials += prod(factorial(3-sum(i==j for i,x,c in used)) for j in range(3))
                if len(set(used))!=len(used):
                    continue
                w = [r.copy() for r in rows]
                for u,(x,pairs) in zip(locs,sel):
                    for i,c in pairs:
                        w[i][u] = x
                unused = [[u for u in a.slots[i] if all(u!=v or i not in TYPES[j]
                           for v,j in zip(locs,types))] for i in range(3)]
                for vals in product(*(permutations([x for x,m in bag.items() for c in range(m)
                              if (i,x,c) not in used]) for i,bag in enumerate(a.bags))):
                    for i in range(3):
                        for u,x in zip(unused[i],vals[i]):
                            w[i][u] = x
                    if any(any(map(int.__eq__,x,x[1:])) for x in w):
                        continue
                    if all(len({x[u] for x in w})==(3 if u not in locs else
                           1 if types[locs.index(u)]==3 else 2) for u in a.ts):
                        check[counts]+=1
        assert trials==a.weight(counts)
    assert seen==check and 0<sum(seen.values())<a.total
    return dict(legal=sum(seen.values()),total=a.total,patterns=len(seen))


def main():
    start = perf_counter()
    toy = tiny()
    w,groups,free,clocks,_ = load()
    ab = [Pins(w,g,free,ts) for g,ts in zip(groups,clocks)]
    results = []
    for t,both,arm in [(0,False,'pins0'),(1,False,'pins1'),(2,False,'pins2single'),(2,True,'pins2both')]:
        row = simulate(ab,8,t,both,100000,arm)
        results.append(row)
        print(row,flush=True)
    ratios = {}
    for label,idx in [('none',[0]),('one',[1]),('two',[2,3]),('both',[3])]:
        ratio = sum(results[i]['mass'] for i in idx)/sum(x['mass'] for x in results)
        limits = []
        for k in range(2):
            v = sum(results[i]['bounds'][k] for i in idx)
            limits.append(v/(v+sum(x['bounds'][1-k] for i,x in enumerate(results) if i not in idx)))
        ratios[label] = [ratio,*limits]
    print(ratios)
    write('pins',dict(toy=toy,results=results,ratios=ratios,seconds=perf_counter()-start))


if __name__=='__main__':
    main()
