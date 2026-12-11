"""Exploratory menu, rank by exact finite-population tail."""
from math import comb
from fractions import Fraction
from functools import lru_cache
from random import Random
from time import perf_counter
import json
import screen as sc
import replay

W=(26,6,7)
GROUPS=((0,1,2),(3,),(4,5),(6,7,8))
MENU=[(j,mask) for j,d in enumerate(sc.D) for mask in range(1,8)
      if all(d<w for i,w in enumerate(W) if mask>>i&1)]
assert len(MENU)==33


@lru_cache(None)
def rank(n,c,k,x):
    if not x or c==n:
        return Fraction(1)
    return Fraction(sum(comb(c,i)*comb(n-c,k-i) for i in range(x,k+1)),comb(n,k))


def masks(ns,h):
    marks=[]
    for w in W:
        start=(h-(w==26)-24)%w
        marks.append(sc.assemble([sc.bitrows(n,range(24+start,n+24,w)) for n in ns],
                                 [sum(ns[:i]) for i in range(len(ns))]))
    out=[]
    for j,m in MENU:
        v=-1
        for i in range(3):
            if (m>>i)&1:
                v &= marks[i][j]
        out.append(v)
    return out


def stats(bodies,groups):
    ns=[len(a)-24 for a in bodies]
    N=[sum(ns)-len(ns)*d for d in sc.D]
    bits=sc.assemble([sc.events(a) for a in bodies],[sum(ns[:i]) for i in range(len(ns))])
    K=list(map(sc.pop,bits))
    return [(N[j],sc.pop(v),K[j],sc.pop(v&bits[j])) for v,(j,m) in zip(groups,MENU)]


def manual(bodies,h,index):
    j,m=MENU[index]
    d=j+2
    n=c=k=x=0
    for a in bodies:
        for i in range(24,len(a)-d):
            yes=all((i-h+(w==26))//w != (i+d-h+(w==26))//w
                    for bit,w in enumerate(W) if m>>bit&1)
            hit=a[i]==a[i+d] and a[i] not in a[i+1:i+d]
            n+=1
            c+=yes
            k+=hit
            x+=hit and yes
    tail=1-sum(Fraction(comb(k,t)*comb(n-k,c-t),comb(n,c)) for t in range(x))
    return (n,c,k,x),tail


def main():
    start=perf_counter()
    bodies,seams=sc.load()
    physical,_=replay.physical()
    fixed=masks([len(a)-24 for a in bodies],0)
    base=stats(bodies,fixed)
    ranks=[rank(*v) for v in base]
    winner=ranks.index(min(ranks))
    target=ranks[winner]
    details=[dict(lag=j+2,widths=[w for bit,w in enumerate(W) if m>>bit&1],
                  counts=v,rank=float(t)) for (j,m),v,t in zip(MENU,base,ranks)]
    table=[]
    for group in GROUPS:
        rows=[bodies[i] for i in group]
        table.append([stats(rows,masks([len(a)-24 for a in rows],h)) for h in range(546)])

    def total(selected,i):
        return tuple(map(sum,zip(*(r[i] for r in selected))))

    def extreme(selected):
        return any(rank(*total(selected,i))<=target for i in range(len(MENU)))

    common=0
    for h,selected in enumerate(zip(*table)):
        if h==0:
            assert [total(selected,i) for i in range(33)]==base
        v,t=manual(physical,h,winner)
        assert v==total(selected,winner) and t==rank(*v)
        common+=extreme(selected)
    r=Random(45611)
    family=sum(extreme([r.choice(t) for t in table]) for _ in range(19999))
    r=Random(45612)
    shuffled=0
    for _ in range(4999):
        counts=stats([sc.shuffle(a,r) for a in bodies],fixed)
        shuffled+=any(rank(*v)<=target for v in counts)
    info=dict(winner=details[winner],exact=str(target),tails=[common,family,shuffled],
              p=[common/546,(family+1)/20000,(shuffled+1)/5000],seconds=perf_counter()-start)
    print(info)
    (sc.OUT/'recast.json').write_text(json.dumps(dict(**info,menu=details),indent=1)+'\n')


if __name__=='__main__':
    main()
