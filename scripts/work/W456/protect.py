"""Fix copied labels, opening labels and adjacent short-return chains."""
from collections import Counter
import json
from itertools import product, combinations
from math import fsum
from random import Random
from time import perf_counter
import screen as sc
import dependence as dep
import matched
import exact
import replay


def endpoint(n,ks,seams,blocked=(),limit=8):
    # At endpoint j keep remaining quotas and a sliding bit per recently used start.
    # Encode polynomial in base 2^128 (> 112^10 for the largest panel quota).
    assert n**sum(ks)<1<<128
    states={(tuple(ks),0):1}
    for j in range(2,n):
        allowed=[(d,1<<(d-2),128*int(d<=limit and any(j-d<t<=j for t in seams)))
                 for d in sc.D if j>=d and j-d not in blocked and j not in blocked]
        nxt={}
        for (quota,used),value in states.items():
            dest=quota,(used*2)&127
            nxt[dest]=nxt.get(dest,0)+value
            for d,mark,shift in allowed:
                if quota[d-2] and not used&mark:
                    q=quota[:d-2]+(quota[d-2]-1,)+quota[d-1:]
                    dest=q,((used|mark)*2)&127
                    nxt[dest]=nxt.get(dest,0)+(value<<shift)
        states=nxt
    p=sum(v for (q,u),v in states.items() if not any(q))
    return [(p>>(i*128))%2**128 for i in range(1+sum(ks))]


def tiny():
    rng=Random(45641)
    for _ in range(96):
        n=rng.randrange(9,15)
        ks=[0]*7
        for j in rng.sample(range(7),rng.randrange(1,5)):
            ks[j]=1
        blocked=set(rng.sample(range(n),rng.randrange(1,4)))
        seams=rng.sample(range(1,n),2)
        limit=rng.choice([5,6,8])
        rows=[[(i,i+d) for i in range(n-d) if i not in blocked and i+d not in blocked]
              for d,k in zip(sc.D,ks) if k]
        output=[0]*(sum(ks)+1)
        for option in product(*rows):
            if all(len(set(side))==len(option) for side in zip(*option)):
                output[sum(j-i<=limit and any(i<s<=j for s in seams) for i,j in option)]+=1
        assert output==endpoint(n,ks,seams,blocked,limit)
        assert output==exact.polynomial(n,ks,seams,blocked,limit)[0]


def condition(bodies):
    fixed=[set(range(24)) for a in bodies]
    for b,l,r,c,x in dep.atlas():
        fixed[b].update(range(l,r))
        fixed[c].update(range(x,x+r-l))
    before=list(map(len,fixed))
    arcs=[]
    for a,F in zip(bodies,fixed):
        edges=[]
        for i,x in enumerate(a):
            if x in a[i+1:i+9]:
                edges.append((i,a.index(x,i+1,i+9)))
        while True:
            new=F.union(*(set(e) for e in edges if F.intersection(e)))
            if F==new:
                break
            F.update(new)
        assert all((i in F)==(j in F) for i,j in edges)
        arcs.append([(i,j) for i,j in edges if i not in F])
    return fixed,before,arcs


def summarize(hist,H):
    cutoff=next(i for i in range(len(hist)+1) if 20*sum(hist[i:])<=sum(hist))
    return dict(observed=H,mean=sum(i*v for i,v in enumerate(hist))/sum(hist),
                p=sum(hist[H:])/sum(hist),cutoff=cutoff,
                power=[fsum(exact.dist(hist,q)[cutoff:]) for q in matched.Q],
                upper=exact.invert(hist,H) if sum(hist[H+1:]) else None)


def run():
    start=perf_counter()
    tiny()
    bodies,lines=replay.physical()
    fixed,before,arcs=condition(bodies)
    saved=json.loads((sc.OUT/'exact.json').read_text())
    hist={key:[1] for key in ('native','native5','native6','six','seven')}
    observed=Counter()
    details=[]
    labels=set()
    roots=0
    for b,(a,L,F,A) in enumerate(zip(bodies,lines,fixed,arcs)):
        n=len(a)
        available=83-len({a[i] for i in F})
        labels.update(a[i] for i in F)
        roots+=n-len(F)-len(A)
        ks=[sum(j-i==d for i,j in A) for d in sc.D]
        native=[i for i in range(1,n) if L[i]!=L[i-1]]
        old=saved['panels'][b]
        assert endpoint(n,old['counts'],native,set(range(24)))==old['coef']
        details.append(dict(panel=sc.NAMES[b],before=before[b],fixed=len(F),
                            available=available,free_counts=ks,free_hits=len(A)))
        for key,w,limit in [('native',26,8),('native5',26,5),('native6',26,6),
                            ('six',6,5),('seven',7,6)]:
            seams=native if w==26 else list(range(w,n,w))
            observed[key]+=sum(j-i<=limit and any(i<s<=j for s in seams) for i,j in A)
            coef=exact.polynomial(n,ks,seams,F,limit)[0]
            assert coef==endpoint(n,ks,seams,F,limit)
            assert coef==endpoint(n,ks,[n-s for s in seams],{n-i-1 for i in F},limit)
            nxt=[0]*(len(hist[key])+len(coef)-1)
            for i,x in enumerate(hist[key]):
                for j,y in enumerate(coef):
                    nxt[i+j]+=x*y
            hist[key]=nxt
    assert len(set(map(sum,hist.values())))==1
    info=dict(summary={k:summarize(v,observed[k]) for k,v in hist.items()},
              panels=details,missing=83-len(labels),roots=roots,seconds=perf_counter()-start)
    print(info)
    (sc.OUT/'protect.json').write_text(json.dumps(dict(**info,hist=hist),indent=1)+'\n')


if __name__=='__main__':
    run()
