"""Alternative count via joint moments, plus independent acceptance recursion."""
from screen import *
from fractions import Fraction as F
from functools import lru_cache
from math import prod, factorial
from itertools import product


@lru_cache(None)
def paths(h,prev):
    if not sum(h):
        return 1
    total=0
    for i,c in enumerate(h):
        if c and c>(i+1==prev):
            a=list(h)
            a[i]-=1
            if i:
                a[i-1]+=1
            total+=(c-(i+1==prev))*paths(tuple(a),i)
    return total


def accept(p,gs):
    loc={}
    good=[]
    for j,g in enumerate(gs):
        c=Counter(E[p][i] for i in g)
        h=tuple(list(c.values()).count(t) for t in range(1,max(c.values())+1))
        good.append(F(paths(h,0)*prod(factorial(n) for n in c.values()),factorial(len(g))))
        for i in g:
            loc[i]=j
    u=prod(good)
    for i in range(len(E[p])-1):
        a,b=loc.get(i,-1),loc.get(i+1,-1)
        if a==b:
            continue
        left,right=(gs[a] if a>=0 else [i]),(gs[b] if b>=0 else [i+1])
        prob=F(sum(E[p][j]==E[p][k] for j in left for k in right),len(left)*len(right))
        u-=prob*prod(q for j,q in enumerate(good) if j!=a and j!=b)
    return u


def patterns():
    for t in combinations(range(2,9),3):
        for pred in product(*(range(k-1) for k in t)):
            v=list(range(9))
            for a,b in zip(pred,t):
                v[b]=v[a]
            if no_doubles(v) and all(v[a]==a for a in pred):
                yield tuple(tuple(j for j in range(9) if v[j]==i)
                            for i in set(pred))


P=list(patterns())
assert len(P)==1050


@lru_cache(None)
def decompose(req):
    # All splits by the part containing the first marked group.
    out=Counter()
    for mask in range(1,1<<len(req),2):
        a,b=[],[]
        for j,q in enumerate(req):
            (a if mask>>j&1 else b).append(q)
        out[tuple(a),tuple(b)]+=1
    return out


def alt(p,row):
    gs=blocks[row][p]
    h=[Counter(E[p][i] for i in g) for g in gs]
    @lru_cache(None)
    def single(req):
        # Cumulant for one glyph. All joint factorial moments depend only
        # on the capacities of that glyph in the indicated shuffle blocks.
        inds=sorted(set(i for b in req for i in b))
        profiles=Counter(tuple(c[i] for i in inds) for c in colors)
        return sum(n*cumulant(tuple(zip(inds,k)),req) for k,n in profiles.items())

    colors=[tuple(c[x] for c in h) for x in set(E[p])]
    @lru_cache(None)
    def moment(cap,req):
        v=dict(cap)
        ways=1
        for b in req:
            for i in b:
                ways*=v[i]
                v[i]-=1
        return ways

    @lru_cache(None)
    def cumulant(cap,req):
        return moment(cap,req)-sum(n*cumulant(cap,a)*moment(cap,b)
                                   for (a,b),n in decompose(req).items() if b)

    @lru_cache(None)
    def total(req):
        if not req:
            return 1
        return sum(n*single(a)*total(b) for (a,b),n in decompose(req).items())

    @lru_cache(None)
    def probability(req):
        return F(total(req),moment(tuple(enumerate(map(len,gs))),req))

    # Slide the core first. Admit if one of its three envelopes exists.
    index={i:j for j,g in enumerate(gs) for i in g}
    layouts=Counter()
    for i,j in combinations(range(24,len(E[p])-8),2):
        if j-i<12:
            continue
        if any((i-hh,j-hh) in G[p] for hh in (0,1,3)):
            layouts[tuple(index[k+r] for k in (i,j) for r in range(9))]+=1
    demands=Counter()
    for seq,n in layouts.items():
        for z in P:
            demands[tuple(sorted(tuple(seq[i+d] for i in b)
                                 for d in (0,9) for b in z))]+=n
    result=sum(probability(q)*n for q,n in demands.items())/accept(p,gs)
    return result


if __name__=='__main__':
    start=time.monotonic()
    data=json.loads((OUT/'bounds.json').read_text())
    for row in (0,1):
        for p,g in enumerate(G):
            if g:
                a=alt(p,row)
                assert a==F(data[str(row)][PANELS[p]]['rational'])
                print(row,PANELS[p],float(a))
    print('seconds',time.monotonic()-start)
