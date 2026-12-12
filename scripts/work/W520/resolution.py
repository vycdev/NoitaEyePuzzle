"""Exact single-deletion order tail boundary using relative orders."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import comb,factorial
import json,time
import screen as s
import deletion
from profiles import convolve


def row(m):
    # First leg common labels 0..m-1, with one private symbol inserted.
    # LCS is LIS on the second leg's common symbols, independent of spacers.
    hist=[Counter(),Counter()]
    for perm in permutations(range(m)):
        lens=[]
        for i,v in enumerate(perm):
            lens.append(1+max((lens[j] for j in range(i) if perm[j]<v),default=0))
        l=max(lens)
        links=[(i+1,v+1) for i,v in enumerate(perm[:-1]) if perm[i+1]==v+1]
        # Only private insertions breaking a common forward adjacency matter.
        for extra in range(2):
            cuts=Counter({0:m+1-len(links)})
            cuts.update(v for i,v in links)
            breaks=Counter({0:m+1-len(links)}) if extra else Counter({0:1})
            if extra: breaks.update(i for i,v in links)
            for x,n in cuts.items():
                for y,w in breaks.items():
                    best=run=1
                    prev=0
                    for i,v in links:
                        if i==y or v==x: continue
                        run=run+1 if i==prev+1 else 2
                        best=max(best,run)
                        prev=i
                    hist[extra][l-best]+=n*w
    for extra,c in enumerate(hist):
        assert sum(c.values())==factorial(m)*(m+1)**(1+extra)
        if m<=5: assert c==deletion.relative( extra ) if m==5 else c==direct(m,extra)
    joint=convolve(*hist)
    tails={g:str(Fraction(sum(v for k,v in joint.items() if k>=g),sum(joint.values())))
           for g in range(2,2*(m//2)+1)}
    return dict(hist=hist,tails=tails,best=float(Fraction(tails[2*(m//2)])))


def direct(m,extra):
    c=Counter()
    for pos in range(m+1):
        x=list(range(m))
        x.insert(pos,-1)
        for y in permutations(range(m+extra)):
            a,d=s.score(x,y)
            c[a-d]+=1
    return c


def lower(m):
    return Fraction(sum((-1)**j*comb(m-1,j)*factorial(m-j) for j in range(m))-1,factorial(m))


if __name__=='__main__':
    start=time.monotonic()
    out={m:row(m) for m in range(3,9)}
    print([(m,r['best']) for m,r in out.items()])
    bounds={m:str(lower(m)) for m in range(3,20)}
    assert all(lower(m)>=Fraction(1,3) for m in bounds)
    (s.OUT/'resolution.json').write_text(json.dumps(dict(rows=out,bounds=bounds),indent=1)+'\n')
    print(time.monotonic()-start)
