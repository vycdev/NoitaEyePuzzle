"""Generator-specific power bounds and known-law LR calibration on synthetic data only."""
from bisect import bisect_left
from fractions import Fraction
from itertools import product
from math import sqrt, log, exp, fsum
from random import Random
from time import perf_counter
import json
import screen as sc
from check import interval


def geometry(n,seams,m):
    origin=0
    for i in range(n):
        if i in seams:
            origin=i
        total=min(i,m)
        kept=min(total,max(1,i-origin))
        if total>kept:
            yield i,total,kept


def bound(panels,m,r,N=83):
    factors=[]
    for n,seams in panels:
        for i,total,kept in geometry(n,seams,m):
            row=[]
            for b in range(kept):
                Z=N-1-b*(1-r)
                for a in range(total-kept+1):
                    p=a/Z
                    row.append((1-p+sqrt(r)*p)/sqrt(1-(1-r)*p))
            factors.append(min(row))
    logA=fsum(map(log,factors))
    A=exp(logA)
    ceiling=(sqrt(.05)*A+sqrt(.95)*sqrt(max(0,1-A*A)))**2 if A>sqrt(.05) else 1.
    return dict(m=m,r=r,steps=len(factors),affinity_lower=A,ceiling=ceiling)


def hard(panels,m,N=83):
    ratio=Fraction(1)
    for n,seams in panels:
        for i,total,kept in geometry(n,seams,m):
            ratio*=Fraction(N-total,N-kept)
    return float(1-Fraction(19,20)*ratio)


def tiny():
    passed=0
    for n,m,N in [(6,2,4),(7,3,4),(7,4,5)]:
        for seam in range(1,n):
            mass=Fraction()
            for word in product(range(N),repeat=n):
                if any(word[i] in word[max(0,i-m):i] for i in range(n)):
                    continue
                p=Fraction(1)
                for i in range(n):
                    start=0 if i<seam else seam
                    banned=set(word[max(0,i-m,min(i-1,start)):i])
                    p/=N-len(banned)
                mass+=p
            assert hard([(n,[seam])],m,N)==float(1-Fraction(19,20)*mass)
            passed+=1
    return passed


def simulate(spec,r,reset,rng,audit=False):
    terms=[]
    alt=[]
    for n,seams,prev in spec:
        seq=[]
        line=0
        for i in range(n):
            if i in seams:
                line=i
            start=max(0,i-8)
            row=max(start,line)
            active=seq[row if reset else start:]
            while True:
                x=rng.randrange(83)
                if x!=prev and (x not in active or rng.random()<r):
                    break
            if max(start,line)>start and i-start>max(1,i-line):
                s=set(seq[start:])-{prev}
                b=set(seq[row:])-{prev}
                terms.append(log((82-(1-r)*len(s))/(82-(1-r)*len(b)))
                             -int(x in s-b)*log(r))
            if audit:
                def prob(history):
                    weights=[0 if y==prev else r if y in history else 1 for y in range(83)]
                    return weights[x]/fsum(weights)
                alt.append(log(prob(seq[max(line,i-8):])/prob(seq[max(0,i-8):])))
            seq.append(x)
            prev=x
    ll=fsum(terms)
    if audit:
        assert abs(ll-fsum(alt))<1e-10
    return ll


def main():
    start=perf_counter()
    tiny_n=tiny()
    body,seams=sc.load()
    spec=[(len(a)-24,{s-24 for s in ss},a[23]) for a,ss in zip(body,seams)]
    panels=[(n,t) for n,t,_ in spec]
    bounds=[]
    for m in sc.D:
        for r in [0,.25,.5,.75,.9]:
            b=bound(panels,m,r)
            if r==0:
                b['exact']=hard(panels,m)
                assert b['exact']<=b['ceiling']+1e-10
            bounds.append(b)
    rows=[]
    for j,r in enumerate([.25,.5,.75,.9],1):
        rng=Random(45650+j)
        cal=sorted(simulate(spec,r,False,rng) for _ in range(1999))
        rates=[]
        for reset in (False,True):
            n=2048
            calls=0
            for i in range(n):
                ll=simulate(spec,r,reset,rng,i==0)
                calls+=(2000-bisect_left(cal,ll-1e-12))<=100
            rates.append(dict(calls=calls,rate=calls/n,interval=interval(calls,n)))
        rows.append(dict(r=r,stream=rates[0],reset=rates[1]))
        print(rows[-1],flush=True)
    info=dict(tiny=tiny_n,bounds=bounds,trials=rows,seconds=perf_counter()-start)
    (sc.OUT/'oracle.json').write_text(json.dumps(info,indent=1)+'\n')
    print(info['seconds'])


if __name__=='__main__':
    main()
