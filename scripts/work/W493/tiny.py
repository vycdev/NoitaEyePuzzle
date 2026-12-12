"""Brute-force six-name assignment versus permutation orbits."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import factorial
import numpy as np
from main import plan,dump

x = np.array([[3,3,1,1,0,0],[3,3,0,0,1,1]])
opening = np.zeros_like(x,bool)
opening[0,2]=opening[1,4]=True
actual = opening.copy()
actual[:,0]=True
assert [(u,c,len(f),n) for u,c,f,n in plan(x,opening,actual) if n]==[(0,3,2,1),(1,3,2,1)]
obs = sum(sum(t)**2 for t in zip(*x))
rows = []
for labels in [None,*product(range(2),repeat=2)]:
    mask = opening.copy()
    if labels is not None:
        mask[0,labels[0]]=mask[1,labels[1]]=True
    def orbit(v,m):
        f=np.flatnonzero(~m)
        for perm in permutations(f):
            y=v.copy()
            y[f]=v[list(perm)]
            yield y
    def direct(v,m):
        for y in product([0,1,3],repeat=6):
            if sorted(y)==sorted(v) and all(y[i]==v[i] for i in np.flatnonzero(m)):
                yield y
    a = Counter(sum((i+j)**2 for i,j in zip(u,v)) if min(u+v)>0 else -1
                for u,v in product(*(orbit(*t) for t in zip(x,mask))))
    b = Counter(40+2*sum(i*j for i,j in zip(u,v)) if all(i or j for i,j in zip(u,v)) else -1
                for u,v in product(*(direct(*t) for t in zip(x,mask))))
    assert all(a[t]*b.total()==b[t]*a.total() for t in set(a)|set(b))
    assert a.total()==factorial(5-int(labels is not None))**2 and a[-1]
    n = a.total()-a[-1]
    mu = Fraction(sum(int(k)*v for k,v in a.items() if k>0),n)
    var = sum((int(k)-mu)**2*v for k,v in a.items() if k>0)/n
    z_signed_square=(int(obs)-mu)*abs(int(obs)-mu)/var
    rows.append(dict(labels=labels,counts={str(k):v for k,v in a.items()},direct=b.total(),
                     accepted=n,mean=str(mu),variance=str(var),signed_z2=str(z_signed_square)))
rank = sum(Fraction(r['signed_z2'])<=Fraction(rows[1]['signed_z2']) for r in rows[1:])
dump('tiny',dict(rows=rows,rank=rank,obs=obs))
print(rows,rank)
