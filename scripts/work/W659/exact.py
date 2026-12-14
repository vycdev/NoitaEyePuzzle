"""Finite conditional sign distributions from forced equalities, no Monte Carlo."""
from sim import *
from collections import Counter
from math import comb,perm
from functools import lru_cache
from fractions import Fraction
from itertools import permutations

@lru_cache(None)
def ways(sizes,seats):
    # First labeled component chooses a letter, then takes ordered distinct seats.
    if not sizes: return 1
    a=sizes[0]
    total=0
    for b,n in Counter(seats).items():
        if b<a: continue
        left=list(seats)
        left.remove(b)
        if b-a>=2: left.append(b-a)
        total+=n*perm(b,a)*ways(sizes[1:],tuple(sorted(left)))
    return total

@lru_cache(None)
def byletter(sizes,seats):
    # Independent DP. Process one letter at a time, allocating any subset of components.
    if not sizes: return 1
    if not seats or seats[-1]<max(sizes): return 0
    cap=seats[-1]
    kinds=sorted(Counter(sizes).items())
    def choose(i,used,left):
        if i==len(kinds): return perm(cap,used)*byletter(left,seats[:-1])
        a,m=kinds[i]
        return sum(comb(m,k)*choose(i+1,used+a*k,left+(a,)*(m-k))
                   for k in range(min(m,(cap-used)//a)+1))
    return choose(0,0,())

def distribution(pairs,seats):
    n=sum(seats)
    denominator=perm(n,n)
    size=1<<len(pairs)
    inclusive=[]
    for mask in range(size):
        groups=[]
        for i,(a,b) in enumerate(pairs):
            if mask>>i&1:
                joined={a,b}
                left=[]
                for g in groups:
                    if joined & g: joined.update(g)
                    else: left.append(g)
                groups=left+[joined]
        sizes=tuple(sorted(map(len,groups),reverse=True))
        count=ways(sizes,seats)
        assert count==byletter(tuple(reversed(sizes)),seats)
        inclusive.append(count*perm(n-sum(sizes),n-sum(sizes)))
    mass=inclusive.copy()
    for i in range(len(pairs)):
        for mask in range(size):
            if not (mask>>i&1): mass[mask]-=mass[mask|(1<<i)]
    assert min(mass)>=0 and sum(mass)==denominator
    for j in range(len(pairs)):
        actual=sum(v for mask,v in enumerate(mass) if mask>>j&1)
        assert actual==sum(perm(b,2) for b in seats)*perm(n-2,n-2)
    # Independent direct inclusion-exclusion on zero, singleton and selected joint patterns.
    for mask in [0,size-1,size//3,2*size//3]+[1<<i for i in range(len(pairs))]:
        assert mass[mask]==sum((-1)**bin(i^mask).count('1')*v
              for i,v in enumerate(inclusive) if i&mask==mask)
    return mass

def tiny():
    pairs=[(0,1),(1,2),(2,0),(2,4),(3,5),(5,6)]
    seats=(2,2,3)
    ref=Counter()
    for a in permutations('AABBCCC'):
        ref[sum((a[u]==a[v])<<i for i,(u,v) in enumerate(pairs))]+=1
    assert distribution(pairs,seats)==[ref[i] for i in range(64)]

def analyze(key,pool,e):
    pairs=[t.PAIRS[p] for pair in pool for p in pair]
    seats=tuple(sorted(Counter(key).values()))
    mass=distribution(pairs,seats)
    total=sum(mass)
    law=Counter()
    unscaled=0
    for mask,v in enumerate(mass):
        if not v: continue
        signs=[((mask>>(2*i))&1)-((mask>>(2*i+1))&1) for i in range(len(pool))]
        x=sum(a*(e[p]-e[q]) for a,(p,q) in zip(signs,pool))
        unscaled+=x*v
        law[Fraction(x,199*max(1,sum(map(abs,signs))))]+=v
    assert unscaled==0
    mu=sum(x*v for x,v in law.items())/total
    tv=Fraction(sum(abs(law[x]-law[-x]) for x in set(law)|{-x for x in law}),2*total)
    return dict(m=len(pool),mean=str(mu),delta=float(mu),reflectionTV=str(tv),tv=float(tv),
                patterns=len(mass),support=len(law),edges=pool)

if __name__=='__main__':
    tic=time.monotonic()
    tiny()
    report={}
    for tag in CELLS:
        rows={}
        for i,(key,v) in enumerate(graphs(tag)):
            pool=list(edges(*v['D']))
            if len(pool)<=7: rows[i]=analyze(key,pool,v['E'][1])
        report[tag]=rows
        print(tag,len(rows),sum(x['mean']!='0' for x in rows.values()),flush=True)
    save('exact',dict(seconds=time.monotonic()-tic,rows=report))
