"""Count feasible schedules by crossing count without enumerating words."""
from collections import Counter
from itertools import combinations, product
from math import comb, prod, fsum, sqrt, exp, log
from random import Random
from time import perf_counter
import json
import screen as sc
import matched


def polynomial(n,ks,seams,blocked=(),limit=8):
    # Low six state bits flag endpoints i+2 ... i+7 taken by earlier starts.
    # Higher bits are a mixed-radix encoding of counts already used.
    # Coefficients of z^H are packed as base-2^width digits of an integer.
    width=prod(comb(n-d,k) for k,d in zip(ks,sc.D)).bit_length()
    dims=prod(k+1 for k in ks)
    step=[prod(k+1 for k in ks[:j]) for j in range(7)]
    options=[]
    for r in range(dims):
        choices=[(d,1<<(d-2),s<<6) for d,s,k in zip(sc.D,step,ks) if r//s%(k+1)<k]
        options.append(choices)
    counts={0:1}
    largest=1
    for i in range(n-2):
        inc={d:width*int(d<=limit and any(i<s<=i+d for s in seams))
             for d in sc.D if i+d<n and i not in blocked and i+d not in blocked}
        nxt={}
        for state,v in counts.items():
            mask=state&63
            key=(state&~63)+(mask>>1)
            nxt[key]=nxt.get(key,0)+v
            for d,bit,bump in options[state>>6]:
                if not mask&bit and d in inc:
                    dest=key+bump+(bit>>1)
                    nxt[dest]=nxt.get(dest,0)+(v<<inc[d])
        counts=nxt
        largest=max(largest,len(counts))
    total=counts.get((dims-1)<<6,0)
    # A final coefficient cannot carry because unconstrained subset counts bound it.
    assert total.bit_length()<=width*(1+sum(ks))
    return [(total>>(i*width))&((1<<width)-1) for i in range(sum(ks)+1)],largest


def brute(n,ks,seams):
    rows=[list(combinations(range(n-d),k)) for k,d in zip(ks,sc.D)]
    res=[0]*(sum(ks)+1)
    for sets in product(*rows):
        paths=[(i,i+d) for d,items in zip(sc.D,sets) for i in items]
        if len(set(i for i,j in paths))==len(paths)==len(set(j for i,j in paths)):
            res[sum(any(i<s<=j for s in seams) for i,j in paths)]+=1
    return res


def dist(hist,q):
    weights=[x*q**i for i,x in enumerate(hist)]
    return [w/fsum(weights) for w in weights]


def invert(hist,h):
    left,right=0.,100.
    for _ in range(80):
        q=(left+right)/2
        if fsum(dist(hist,q)[:h+1])<.05:
            right=q
        else:
            left=q
    return right


def main():
    start=perf_counter()
    rng=Random(45631)
    for _ in range(160):
        n=rng.randrange(9,15)
        ks=[0]*7
        for j in rng.sample(range(7),rng.randrange(1,5)):
            ks[j]=rng.randrange(1,min(2,n-j-2)+1)
        if sum(ks)>5:
            ks=[int(k>0) for k in ks]
        seams=rng.sample(range(1,n),2)
        assert polynomial(n,ks,seams)[0]==brute(n,ks,seams)
    bodies,seams=sc.load()
    hist=[1]
    panels=[]
    h=0
    for a,ss in zip(bodies,seams):
        hits=sc.events(a)
        ks=list(map(sc.pop,hits))
        for m,v in zip(sc.bitrows(len(a)-24,ss),hits):
            h+=sc.pop(m&v)
        coef,largest=polynomial(len(a)-24,ks,[s-24 for s in ss])
        print(len(a),ks,largest,sum(coef),flush=True)
        panels.append(dict(counts=ks,coef=coef,max_states=largest))
        nxt=[0]*(len(hist)+len(coef)-1)
        for i,x in enumerate(hist):
            for j,y in enumerate(coef):
                nxt[i+j]+=x*y
        hist=nxt
    assert h==12 and sum(hist)==prod(sum(row['coef']) for row in panels)
    threshold=next(i for i in range(len(hist)) if 20*sum(hist[i:])<=sum(hist))
    info=dict(h=h,p=sum(hist[h:])/sum(hist),threshold=threshold,upper=invert(hist,h))
    rows=[]
    for q in matched.Q:
        p=dist(hist,q)
        mean=fsum(i*v for i,v in enumerate(p))
        sd=sqrt(fsum((i-mean)**2*v for i,v in enumerate(p)))
        rows.append(dict(q=q,mean=mean,sd=sd,power=fsum(p[threshold:])))
    info.update(weights=rows,seconds=perf_counter()-start)
    print(info)
    (sc.OUT/'exact.json').write_text(json.dumps(dict(**info,panels=panels,hist=hist),indent=1)+'\n')


if __name__=='__main__':
    main()
