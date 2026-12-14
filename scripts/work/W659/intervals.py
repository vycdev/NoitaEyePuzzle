"""Invert binomial tails for exact equal-tailed intervals, no package needed."""
from math import comb, fsum

def cdf(k,n,p):
    if p==0: return 1
    if p==1: return int(k==n)
    # Start at the mode to avoid underflow and normalize.
    j=min(n,int((n+1)*p))
    w=[0.]*(n+1)
    w[j]=1.
    for i in range(j,0,-1):
        w[i-1]=w[i]*i/(n-i+1)*((1-p)/p)
    for i in range(j,n):
        w[i+1]=w[i]*(n-i)/(i+1)*(p/(1-p))
    return fsum(w[:k+1])/fsum(w)

def upper(k,n,tail):
    if k==n: return 1.
    a,b=0.,1.
    for _ in range(55):
        x=(a+b)/2
        if cdf(k,n,x)>tail: a=x
        else: b=x
    return (a+b)/2

def ci(k,n,m=2):
    tail=.025/m
    a,b=1-upper(n-k,n,tail),upper(k,n,tail)
    verdict='disqualifies' if a>.05 else ('qualifies' if b<=.05 else 'UNCLEAR')
    return dict(n=n,k=k,rate=k/n,interval=[a,b],decision=verdict)
