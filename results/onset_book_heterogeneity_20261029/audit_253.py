"""Independent elementary counters and row-label exhaustive oracles."""
import collections, itertools, math
from fractions import Fraction

def direct_counter(S):
    cuts=[24,24,24,5,9,5,20,20,20];bodies=[s[c:] for s,c in zip(S,cuts)]
    cc=[collections.Counter(s) for s in bodies];N=sum(map(len,bodies));allc=collections.Counter(v for s in bodies for v in s)
    b=sum((Fraction(allc[a])-Fraction(N,83))**2/Fraction(N,83) for a in range(83))
    C6=sum(Fraction(166*sum(x[a]*y[a] for a in range(83))-2*len(s)*len(t),N) for (x,s),(y,t) in itertools.combinations(zip(cc,bodies),2))
    hits=[0 for _ in range(64)];opps=hits.copy()
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            a,bod=S[i],S[j];common=0
            for x,y in zip(a,bod):
                if x!=y:break
                common+=1
            if common==0 or common==min(len(a),len(bod)):continue
            for pos in range(common+1,min(len(a),len(bod),common+65)):
                k=pos-common-1;opps[k]+=1
                if a[pos]==bod[pos]:hits[k]+=1
    s2=sum(hits[0:32]);early=sum(hits[0:8]);corner=b>=Fraction('110.904') and s2<=66
    onset=corner and C6>=Fraction('32.5091324') and s2!=0 and Fraction(early,s2)<=Fraction(227,1000)
    return dict(b=b,C6=C6,lag_counts=hits,opportunities=opps,corner=corner,onset=onset)

def direct_pearson(design,xs):
    T=Fraction(0)
    for d,x in zip(design,xs):
        N=sum(d['ns']);m=sum(x)
        if m==0 or m==N or len(x)==1:continue
        for n,y in zip(d['ns'],x):
            for observed,expected in [(y,Fraction(n*m,N)),(n-y,Fraction(n*(N-m),N))]:T+=(observed-expected)**2/expected
    return T

def exhaustive_labels(design,xs):
    """Separate oracle enumerates labelled event subsets, not count vectors."""
    T=direct_pearson(design,xs);strata=[]
    for d,x in zip(design,xs):
        labels=[j for j,n in enumerate(d['ns']) for _ in range(n)];v=[]
        for ids in itertools.combinations(range(len(labels)),sum(x)):
            counts=[0]*len(d['ns'])
            for i in ids:counts[labels[i]]+=1
            v.append(counts)
        strata.append(v)
    values=[direct_pearson(design,z) for z in itertools.product(*strata)]
    return Fraction(sum(v>=T for v in values),len(values))
