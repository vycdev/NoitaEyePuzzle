"""Enumerate all run geometries through the decision boundary."""
from collections import Counter
from fractions import Fraction
from math import comb
from time import perf_counter
from exact import joint
from screen import tails, write
from power import length_curve


def iid(n):
    counts = []
    for t in range(3):
        s = 8-3*t
        if n<s+t:
            counts.append(0)
        else:
            counts.append(comb(n,t)*comb(n-t,s)*83**t*(3*83*82)**s*(83*82*81)**(n-t-s))
    return Fraction(counts[-1],sum(counts))


def record(d,shape,tail):
    d['total'] += 1
    d['pass'] += 20*tail<=1
    if 'min' not in d or tail<d['min'][0]:
        d['min'] = (tail,shape)
    if 'max' not in d or tail>d['max'][0]:
        d['max'] = (tail,shape)


def main():
    start = perf_counter()
    for n,val,ok in length_curve(True):
        assert float(iid(n))==val and (20*iid(n)<=1)==ok
    # Enumerate P coefficients at most eight. Each subtree reuses its prefix law.
    pieces = {n:[(p,t,m) for (p,t),m in joint(83,[n]).items() if p<=8] for n in range(1,36)}
    data = {k:{n:{'total':0,'pass':0} for n in range(4,37)} for k in (2,4)}

    def extend(shape,n,law):
        for size in range(shape[-1] if shape else 1,min(35,36-n)+1):
            shape2 = shape+(size,)
            new = Counter()
            for (p,t),v in law.items():
                for r,u,z in pieces[size]:
                    if p+r<=8:
                        new[p+r,t+u] += v*z
            m = n+size
            if len(shape2)>=2 and m>=4:
                tail = Fraction(new[8,2],new[8,0]+new[8,1]+new[8,2])
                if m==17:
                    direct = joint(83,shape2)
                    assert new=={key:v for key,v in direct.items() if key[0]<=8}
                    assert tail==tails(direct,8,2)[0]
                for k in data:
                    if len(shape2)>=k:
                        record(data[k][m],shape2,tail)
            if m+size<=36:
                extend(shape2,m,new)
    extend((),0,{(0,0):1})
    for k in data:
        for n,d in data[k].items():
            for label in ('min','max'):
                p,s = d[label]
                d[label] = [float(p),s]
            if n in [17,34,35,36]:
                print(k,n,d)
    write('geometry',dict(data=data,seconds=perf_counter()-start))


if __name__=='__main__':
    main()
