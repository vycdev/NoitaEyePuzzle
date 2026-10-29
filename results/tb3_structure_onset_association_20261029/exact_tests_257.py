"""Exact conditional two-stratum tests; no data access at import."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
from bisect import bisect_left,bisect_right
from functools import lru_cache

def distribution(values,k):
    return _distribution(tuple(sorted(values)),k)

@lru_cache(maxsize=128)
def _distribution(values,k):
    """Exact multiset of sums over distinct labelled k-subsets, ties included."""
    assert 0<=k<=len(values)
    states=[Counter() for _ in range(k+1)];states[0][0]=1
    for value,n in Counter(values).items():
        nxt=[Counter() for _ in range(k+1)]
        for used in range(k+1):
            for total,weight in states[used].items():
                for j in range(min(n,k-used)+1):
                    nxt[used+j][total+j*value]+=weight*comb(n,j)
        states=nxt
    assert sum(states[k].values())==comb(len(values),k)
    return states[k]

def midranks(values):
    counts=Counter(values); rank={}; offset=0
    for v in sorted(counts):
        rank[v]=2*offset+counts[v]+1;offset+=counts[v]
    return [rank[x] for x in values]

def test(strata,binary=False):
    """strata is [(values, onset flags), ...]; inclusive absolute centered tail."""
    pieces=[]; observed=0; mean=Fraction(); denominator=1
    for values,flags in strata:
        assert len(values)==len(flags) and all(type(x) is bool for x in flags)
        n=len(values);k=sum(flags);scores=list(map(int,values)) if binary else midranks(values)
        assert n>0
        observed+=sum(s for s,f in zip(scores,flags) if f)
        mean+=Fraction(k*sum(scores),n); denominator*=comb(n,k)
        pieces.append(distribution(scores,k))
    # Evaluate inclusive tails by cumulative counts; no huge convolution is
    # materialized. Boundaries are exact integers even for fractional centers.
    assert len(pieces)==2
    distance=abs(Fraction(observed)-mean)
    if distance==0:
        numerator=denominator
    else:
        low=mean-distance; high=mean+distance
        left=low.numerator//low.denominator
        right=-((-high.numerator)//high.denominator)
        d1=pieces[1];xs=sorted(d1);prefix=[0]
        for x in xs:prefix.append(prefix[-1]+d1[x])
        numerator=0
        for x,w in pieces[0].items():
            below=prefix[bisect_right(xs,left-x)]
            above=prefix[-1]-prefix[bisect_left(xs,right-x)]
            numerator+=w*(below+above)
    return {'numerator':numerator,'denominator':denominator,'observed':observed,'mean':str(mean)}

def holm(pvalues,alpha=Fraction(1,100)):
    """Holm adjusted p-values as exact fractions, original ordering."""
    order=sorted(range(len(pvalues)),key=lambda i:pvalues[i]); ans=[None]*len(order);running=Fraction()
    for j,i in enumerate(order):
        running=max(running,min(Fraction(1),pvalues[i]*(len(order)-j)));ans[i]=running
    return ans,[p<=alpha for p in ans]

def selftest():
    # Independent explicit enumeration covers tied ranks, complements, empty/full
    # selections, discrete inclusive boundaries, and pooled stratum convolution.
    cases=[([0,0,1,1],2),([2,2,2],1),([0,1,2,2,4],0),([0,1,2,2,4],5),([1,1,3,7,7],3)]
    for vals,k in cases:
        ranks=midranks(vals)
        for seq in (vals,ranks):
            brute=Counter(sum(seq[i] for i in ix) for ix in combinations(range(len(seq)),k))
            assert brute==distribution(seq,k)
            assert distribution(seq,k)==Counter({sum(seq)-x:y for x,y in distribution(seq,len(seq)-k).items()})
    vals=[[0,0,1,1],[0,1,1]]; flags=[[True,False,False,True],[False,True,False]]
    ans=test(list(zip(vals,flags)),True); mean=Fraction(ans['mean']);obs=ans['observed']; count=den=0
    for a in combinations(range(4),2):
        for b in combinations(range(3),1):
            v=sum(vals[0][i] for i in a)+sum(vals[1][i] for i in b);den+=1;count+=abs(v-mean)>=abs(obs-mean)
    assert (count,den)==(ans['numerator'],ans['denominator'])
    # Independent full label enumeration for tied-rank pooled tails, including
    # both inclusive equality boundaries and onset-complement invariance.
    vals=[[1,1,3,4],[0,0,2,5]]
    for flags in ([[True,True,False,False],[True,False,False,False]], [[False,False,True,True],[False,True,True,True]], [[False]*4,[True]*4]):
        rr=[midranks(v) for v in vals]; ks=[sum(f) for f in flags]
        center=sum((Fraction(k*sum(r),len(r)) for k,r in zip(ks,rr)),Fraction())
        obs=sum(sum(x for x,f in zip(r,fs) if f) for r,fs in zip(rr,flags));hits=total=0
        for a in combinations(range(4),ks[0]):
            for b in combinations(range(4),ks[1]):
                value=sum(rr[0][i] for i in a)+sum(rr[1][i] for i in b)
                hits+=abs(value-center)>=abs(obs-center);total+=1
        actual=test(list(zip(vals,flags)));assert (hits,total)==(actual['numerator'],actual['denominator'])
    adjusted,decisions=holm([Fraction(1,1000),Fraction(1,100),Fraction(1,2)])
    assert adjusted==[Fraction(3,1000),Fraction(1,50),Fraction(1,2)] and decisions==[True,False,False]
    print('tiny exact distribution, ties, complements, inclusive tail, degenerate strata and Holm: PASS')
if __name__=='__main__':selftest()
