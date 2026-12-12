"""Independent rank polynomial for unrestricted within-panel multiset shuffles."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import comb, factorial, perm, prod
import json
from time import perf_counter
from pins import interval
from screen import OUT, write
from support import independent


def unrestricted(bags,n):
    # Mark AB, AC, BC and ABC respectively. At most one mark per position.
    poly = {(0,0,0,0):1}
    for x in sorted(set.union(*(set(b) for b in bags))):
        a,b,c = [d[x] for d in bags]
        if (a>0)+(b>0)+(c>0)<2:
            continue
        atom = {}
        for t in range(1+min(a,b,c)):
            for u in range(1+min(a-t,b-t)):
                for v in range(1+min(a-u-t,c-t)):
                    for w in range(1+min(b-u-t,c-v-t)):
                        idx = (u,v,w,t)
                        atom[idx] = (perm(a,u+v+t)*perm(b,u+w+t)*perm(c,v+w+t)
                                     //prod(map(factorial,idx)))
        nxt = Counter()
        for i,k in poly.items():
            for j,m in atom.items():
                z = tuple(p+q for p,q in zip(i,j))
                if sum(z)<=n:
                    nxt[z]+=k*m
        poly = nxt
    sizes = [sum(bag.values()) for bag in bags]
    marked = Counter()
    for (u,v,w,t),k in poly.items():
        fixed = [u+v+t,u+w+t,v+w+t]
        completions = prod(factorial(r-s) for r,s in zip(sizes,fixed))
        marked[u+v+w,t] += perm(n,u+v+w+t)*k*completions
    # (x-1)^s (x^3 y - 3x + 2)^t converts inclusive marks to exact scores.
    law = Counter()
    for (s,t),k in marked.items():
        for i in range(s+1):
            for j in range(t+1):
                for l in range(t-j+1):
                    law[i+3*j+l,j] += (k*comb(s,i)*(-1)**(s-i)*comb(t,j)*comb(t-j,l)
                                        *(-3)**l*2**(t-j-l))
    assert min(law.values())>=0 and sum(law.values())==prod(map(factorial,sizes))
    return +law


def brute():
    tests = []
    for words in [('011','122','012'),('0001','0012','0110'),('0122','0122','0122')]:
        for n in range(1,len(words[0])+1):
            direct = Counter()
            for a,b,c in product(*(permutations(s) for s in words)):
                sizes = [len(set(v)) for v in zip(a[:n],b,c)]
                direct[sizes.count(2)+3*sizes.count(1),sizes.count(1)]+=1
            assert direct==unrestricted(list(map(Counter,words)),n)
            tests.append(sum(direct.values()))
    return tests


def main():
    start = perf_counter()
    toy = brute()
    w,groups,masks,free = independent()
    laws = []
    for g in groups:
        n = len(set.intersection(*(set(free[i]) for i in g)))
        laws.append(unrestricted([Counter(w[i][u] for u in free[i]) for i in g],n))
    masses = Counter()
    for ((p,t),a),((q,u),b) in product(*(d.items() for d in laws)):
        if p+q==8:
            masses[t+u,bool(t and u)] += a*b
    total = prod(sum(law.values()) for law in laws)
    pins = json.loads((OUT/'pins.json').read_text())
    checks = []
    for key,row in zip([(0,False),(1,False),(2,False),(2,True)],pins['results']):
        mass = Fraction(masses[key],total)
        rate = float(mass/Fraction(row['weight']))
        k = row['counts']['accept']+row['counts']['illegal']
        lo,hi = interval(k,row['n'],.001/4)
        checks.append(dict(arm=row['arm'],mass=float(mass),conditional=masses[key]/sum(masses.values()),
                           exact_rate=rate,sample_rate=k/row['n'],limits=[lo,hi]))
        assert lo<=rate<=hi
    print(checks)
    write('moments',dict(toy=toy,checks=checks,law=[[[p,t,n] for (p,t),n in sorted(d.items())]
                                                   for d in laws],seconds=perf_counter()-start))


if __name__=='__main__':
    main()
