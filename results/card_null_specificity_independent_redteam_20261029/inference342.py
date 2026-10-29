"""Exact paired-sign and descriptive containment helpers; group is the unit."""
from math import comb, ceil, isfinite, isnan
from statistics import median

def missing(x): return x is None or (isinstance(x,float) and isnan(x))
def sign_test(pairs):
    plus=minus=tied=absent=0
    differences=[]
    for a,b in pairs:
        if missing(a) or missing(b): absent+=1; continue
        if a==b: tied+=1
        elif a>b: plus+=1
        else: minus+=1
        if isfinite(a) and isfinite(b): differences.append(a-b)
    n=plus+minus
    p=min(1.,2*sum(comb(n,k) for k in range(min(plus,minus)+1))/2**n) if n else 1.
    return dict(positive=plus,negative=minus,ties=tied,missing=absent,p=p,finite_difference_median=median(differences) if differences else None,attainable_floor=min(1.,2**(1-n)))

def holm(ps):
    out=[0.]*len(ps); last=0.
    for rank,i in enumerate(sorted(range(len(ps)), key=lambda i:(ps[i],i))):
        last=max(last,min(1.,(len(ps)-rank)*ps[i])); out[i]=last
    return out

def containment(values,target):
    a=sorted(x for x in values if not missing(x)); n=len(a)
    d=dict(valid=n,missing=len(values)-n,infinite=sum(not isfinite(x) for x in a),below=sum(x<target for x in a),equal=sum(x==target for x in a),above=sum(x>target for x in a))
    if n:
        lo=a[max(1,ceil(.025*n))-1]; hi=a[ceil(.975*n)-1]
        d.update(lower=lo,upper=hi,contains=lo<=target<=hi)
    else: d.update(lower=None,upper=None,contains=None)
    return d
