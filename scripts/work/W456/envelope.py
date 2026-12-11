"""Upper bounds for every level-.05 test of the two supplied simple online laws."""
from fractions import Fraction as F
from collections import defaultdict
from time import perf_counter
from math import prod
import json
import screen as sc
import oracle


def knapsack(atoms):
    # Input maps likelihood ratios to probability under stream.
    left=F(1,20)
    power=F(0)
    for lr in sorted(atoms,reverse=True):
        amount=min(left,atoms[lr])
        power+=lr*amount
        left-=amount
        if not left:
            break
    assert not left
    return power


def high_counts(probs):
    a=[1]
    denom=1
    for p in probs:
        y,d=p.numerator,p.denominator
        denom*=d
        a=[(d-y)*x+y*w for x,w in zip(a+[0],[0]+a)]
    assert sum(a)==denom
    return [F(x,denom) for x in a]


def ceiling(panels,m,r,N=83):
    hi=1/r
    lows=[]
    for n,ss in panels:
        for i,total,kept in oracle.geometry(n,ss,m):
            p=F(total-kept)/(N-1-(1-r)*(kept-1))
            lows.append(1-(1-r)*p)
    lows.sort()
    a=[(1-lo)/(hi-lo) for lo in lows]
    stream=high_counts(a)
    reset=high_counts([hi*x for x in a])
    atoms=defaultdict(F)
    low=high=prod(lows,start=F(1))
    for k,(s,t) in enumerate(zip(stream,reset)):
        assert low*s<=t<=high*s
        x=(t-low*s)/(high-low) if low!=high else 0
        atoms[high]+=x
        atoms[low]+=s-x
        if k<len(lows):
            low*=hi/lows[-k-1]
            high*=hi/lows[k]
    return knapsack(atoms)


def tiny(n,seam,m,r,N):
    atoms=defaultdict(F)
    def visit(a,s,t):
        if len(a)==n:
            atoms[t/s]+=s
            return
        prev=a[-1] if a else None
        row=a[seam:] if len(a)>=seam else a
        u=[0 if x==prev else r if x in a[-m:] else 1 for x in range(N)]
        v=[0 if x==prev else r if x in row[-m:] else 1 for x in range(N)]
        for x in range(N):
            if x!=prev:
                visit(a+[x],s*u[x]/sum(u),t*v[x]/sum(v))
    visit([],F(1),F(1))
    assert sum(atoms.values())==sum(x*y for x,y in atoms.items())==1
    return knapsack(atoms)


def main():
    start=perf_counter()
    passed=0
    for r in [F(1,4),F(1,2),F(3,4),F(9,10)]:
        for m in [2,3]:
            for seam in [1,2,4,5]:
                assert tiny(6,seam,m,r,4)<=ceiling([(6,[seam])],m,r,4)
                passed+=1
    rows=[]
    bodies,seams=sc.load()
    panels=[(len(a)-24,[s-24 for s in ss]) for a,ss in zip(bodies,seams)]
    info=json.loads((sc.OUT/'oracle.json').read_text())
    for b in info['bounds']:
        if not b['r']:
            continue
        r=F(str(b['r']))
        x=ceiling(panels,b['m'],r)
        rows.append(dict(m=b['m'],r=float(r),ceiling=float(x),below_75=x<F(3,4),
                         best=min(float(x),b['ceiling'])))
        print(rows[-1],flush=True)
    (sc.OUT/'envelope.json').write_text(json.dumps(dict(bounds=rows,tiny=passed,
                                                seconds=perf_counter()-start),indent=1)+'\n')


if __name__=='__main__':
    main()
