"""Exact conditional two-stratum tests; no data access at import."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb

def distribution(values,k):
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
    combined=Counter({0:1})
    for d in pieces:
        nxt=Counter()
        for a,x in combined.items():
            for b,y in d.items():nxt[a+b]+=x*y
        combined=nxt
    assert sum(combined.values())==denominator
    distance=abs(Fraction(observed)-mean)
    numerator=sum(weight for value,weight in combined.items() if abs(Fraction(value)-mean)>=distance)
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
    adjusted,decisions=holm([Fraction(1,1000),Fraction(1,100),Fraction(1,2)])
    assert adjusted==[Fraction(3,1000),Fraction(1,50),Fraction(1,2)] and decisions==[True,False,False]
    print('tiny exact distribution, ties, complements, inclusive tail, degenerate strata and Holm: PASS')
if __name__=='__main__':selftest()
