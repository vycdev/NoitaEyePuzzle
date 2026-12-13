"""Finite lower certificate from two panels shared by both references."""
from main import *
from functools import lru_cache
from itertools import permutations, product
from math import factorial

@lru_cache(None)
def ways(hist,ban):
    if not any(hist): return 1
    total=0
    for k,num in enumerate(hist,1):
        choices=num-(ban==k)
        if choices:
            tail=list(hist)
            tail[k-1]-=1
            if k>1: tail[k-2]+=1
            total+=choices*ways(tuple(tail),k-1)
    return total

def legal_total(c,left):
    h=Counter(c.values())
    return ways(tuple(h[i] for i in range(1,5)),c[left])

def glue(c,left):
    # Forbid the first symbol by first computing all join-free words,
    # then subtracting words whose first block belongs to left.
    def terms(force):
        f={0:1}
        for v,k in c.items():
            g=Counter()
            for j in range(1,k+1):
                add=j-int(force and v==left)
                for b,w in f.items():
                    g[b+add]+=w*comb(k-1,j-1)*(-1)**(k-j)*comb(b+add,add)
            f=g
        return sum(f.values())
    return terms(False)-(terms(True) if c[left] else 0)

def good(n,k,avoid):
    # k<=4. A 4-set admits a consecutive AP in its first or last three.
    assert 3<=k<=4
    low=int(avoid)
    for d in range(2,(n-low+1)//2):
        for a in range(low,n-2*d):
            b=a+2*d
            if k==3: yield (a,a+d,b)
            else:
                for u in range(b+2,n): yield (a,a+d,b,u)
                for u in range(low,a-1):
                    if a-u!=d: yield (u,a,a+d,b)

def certify(c,left):
    n=sum(c.values())
    D=legal_total(c,left)
    assert D==glue(c,left)
    eligible=[v for v in c if c[v]>=3]
    starts={}
    singles=0
    for v in eligible:
        starts[v]=sum(1 for _ in good(n,c[v],v==left))
        residual=c.copy()
        del residual[v]
        ways_remaining=legal_total(residual,left)
        assert ways_remaining==glue(residual,left)
        singles+=starts[v]*ways_remaining
    pairs=0
    for v,w in combinations(eligible,2):
        count_rest=factorial(n-c[v]-c[w])
        for a,k in c.items():
            if a not in (v,w): count_rest//=factorial(k)
        pairs+=starts[v]*starts[w]*count_rest
    lower=max(Fraction(),Fraction(singles-pairs,D)) if D else None
    return dict(den=D,single_lower=singles,pair_upper=pairs,positions=starts,
                bound=str(lower),decimal=float(lower) if D else None)

def small():
    for n in range(3,14):
        for k in (3,4):
            for flag in (0,1):
                L=list(good(n,k,flag))
                truth=[P for P in combinations(range(flag,n),k)
                       if all(b-a>=2 for a,b in zip(P,P[1:]))
                       and any(a+c==2*b for a,b,c in zip(P,P[1:],P[2:]))]
                assert sorted(L)==truth
    checks=0
    for s in ('aaabc','aaabbb','aaaabbbc','aaabbccd','aabc','aaaabbcc','aaabbbcd'):
        for left in 'abcz':
            words=[w for w in set(permutations(s)) if w[0]!=left and legal(w)]
            r=certify(Counter(s),left)
            assert len(words)==r['den']
            hits=sum(bool(expand([w],[(0,0,len(w))])) for w in words)
            assert hits>=r['single_lower']-r['pair_upper']
            checks+=1
    return checks

if __name__=='__main__':
    start=time.perf_counter()
    x,runs=load()
    result=dict(checks=small())
    miss=Fraction(1)
    for p in (3,5):
        [(a,b)]=[(a,b) for j,a,b in runs if j==p]
        assert b==len(x[p])
        r=certify(Counter(x[p][a:b]),x[p][a-1])
        result[names[p]]=r
        miss*=1-Fraction(r['bound'])
        print(names[p],r['decimal'],r['positions'])
    result.update(lower=str(1-miss),decimal=float(1-miss),seconds=time.perf_counter()-start)
    print(result['decimal'],ways.cache_info())
    (OUT/'bound.json').write_text(json.dumps(result,indent=1)+'\n')
