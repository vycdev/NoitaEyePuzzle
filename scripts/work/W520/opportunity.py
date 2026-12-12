"""Count margin overlap capacity jointly, including the two different E2 maps."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations,product
from math import comb,prod
import json,time
import screen as s
import replay as r

KEYS=['P01L','P04R','P08R']


def allocations(counts,n):
    # Sampling without replacement. Entries 0,1 are unbound and bound-private.
    out=Counter()
    for chosen in product(*(range(min(n,c)+1) for c in counts[1:])):
        z=(n-sum(chosen),)+chosen
        if not 0<=z[0]<=counts[0]: continue
        out[z]+=prod(comb(c,a) for c,a in zip(counts,z))
    assert sum(out.values())==comb(sum(counts),n)
    return out


def tiny():
    for counts in product(range(3),repeat=4):
        pool=[k for k,c in enumerate(counts) for _ in range(c)]
        for n in range(len(pool)+1):
            assert allocations(counts,n)==Counter(tuple(t.count(k) for k in range(4))
                                                   for t in combinations(pool,n))


def counts(v,n):
    return tuple(v.count(i) for i in range(n))


def enough(x,y):
    return min(sum(x[1:]),sum(y[1:]))>=3 and sum(map(min,x[2:],y[2:]))>=2


def model(b,free,sides):
    lookup={}
    for k in KEYS:
        legs,*maps=sides[k]
        sets=[{m[b[p][i]] for i in free[p] if b[p][i] in m} for (p,idx),m in zip(legs,maps)]
        same=sorted(set.intersection(*sets))
        for (p,idx),m in zip(legs,maps):
            code={a:2+same.index(v) if v in same else 1 for a,v in m.items()}
            pool=[code.get(b[p][i],0) for i in free[p]]
            lookup[k,p]=(code,pool,len(same)+2,len(idx))
    return lookup


def exact(lookup):
    @lru_cache(None)
    def rate(k,selection):
        p={'P01L':'E1','P04R':'W1','P08R':'E3'}[k]
        _,pool,n,w=lookup[k,p]
        weights=allocations(counts(pool,n),w)
        return Fraction(sum(v for x,v in weights.items() if enough(x,selection)),sum(weights.values()))

    def avg_rate(k,p,removed=()):
        _,pool,n,w=lookup[k,p]
        rem=[v for i,v in enumerate(pool) if i not in removed]
        weights=allocations(counts(rem,n),w)
        return sum(v*rate(k,x) for x,v in weights.items())/sum(weights.values())

    # Draw E2's three P01 cells first. Its 20 P04 cells are disjoint.
    _,pool,n,w=lookup['P01L','E2']
    a=d=joint=0
    for ix in combinations(range(len(pool)),w):
        x=rate('P01L',counts([pool[j] for j in ix],n))
        y=avg_rate('P04R','E2',ix)
        a+=x
        d+=y
        joint+=x*y
    a,d,joint=[x/comb(len(pool),w) for x in (a,d,joint)]
    assert d==avg_rate('P04R','E2')
    late=avg_rate('P08R','E5')
    return [a,d,late,joint,(a+d-joint)*late]


def sample(b,free,sides,lookup,arm):
    c=Counter()
    for case in range(50000):
        g=s.rng(arm,case)
        if arm=='opportunity':
            z=s.shuffle_N(b,free,g)
        else:
            z={}
            for p in s.P:
                z[p]=b[p][:]
                vals=[b[p][i] for i in free[p]]
                g.shuffle(vals)
                for i,v in zip(free[p],vals): z[p][i]=v
        flags=[]
        for k in KEYS:
            x,y=s.filters(z,sides[k])
            overlap=Counter(v for i,v in x)&Counter(v for i,v in y)
            flags.append(min(len(x),len(y))>=3 and sum(overlap.values())>=2)
        a,d,h=flags
        c.update(i for i,t in enumerate([a,d,h,a and d,(a or d) and h]) if t)
    return [c[i] for i in range(5)]


def wide_order(b):
    _,cfg=r.geometry(b,200)
    groups=s.strata(b,cfg)
    x,y=r.tokens(b,cfg['P08R'])
    for (p,idx),seq in zip(cfg['P08R'][0],[x,y]):
        assert (p,sorted(i for i,v in seq)) in groups
    u,v=[Counter(t for i,t in seq) for seq in (x,y)]
    assert (len(x),len(y))==(17,6) and set(u)&set(v)=={1,10}
    assert (u[1],u[10],v[1],v[10])==(2,1,1,1)
    c=Counter()
    for i,j,k in permutations(range(17),3):
        if j>k: continue
        a=[-1]*17
        a[i]=10
        a[j]=a[k]=1
        for m,n in permutations(range(6),2):
            z=[-2]*6
            z[m]=10
            z[n]=1
            l,d=s.score(a,z)
            c[l-d]+=1
    assert Fraction(c[1],sum(c.values()))==Fraction(2,3)-Fraction(4,17*6)
    return c


if __name__=='__main__':
    start=time.monotonic()
    b=s.inputs()
    free,sides,_=s.design(b)
    tiny()
    lookup=model(b,free,sides)
    rates=exact(lookup)
    out=dict(exact=list(map(str,rates)),prob=list(map(float,rates)),wide_order=wide_order(b))
    print(out,flush=True)
    for arm in ['unrestricted','opportunity']:
        out[arm]=sample(b,free,sides,lookup,arm)
        print(arm,out[arm],time.monotonic()-start,flush=True)
    (s.OUT/'opportunity.json').write_text(json.dumps(out,indent=2)+'\n')
