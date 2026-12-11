"""Tail count under shared random head relabelling conditional on clean seams."""
from collections import Counter
from itertools import combinations, permutations
from functools import lru_cache
from fractions import Fraction
from math import comb,perm
from random import Random
from time import perf_counter
from screen import load,trie,dump

@lru_cache(None)
def subsets(freq):
    # DP for all elementary symmetric polynomials through degree 20.
    polys=[Counter() for _ in range(21)]
    polys[0][0]=1
    for i,x in enumerate(freq):
        for d in range(min(i+1,20),0,-1):
            for s,c in polys[d-1].items():polys[d][s+x]+=c
    return polys

def terms(seams):
    for j in range(len(seams)+1):
        for selected in combinations(seams,j):
            if len({a for a,b in selected})==len({b for a,b in selected})==j:
                yield dict(selected)

def exact(freq,seams,word):
    n=len(freq)
    u=set(word)
    k=len(u)
    observed=abs(n*sum(freq[x] for x in u)-k*sum(freq))
    num=den=Fraction()
    for partial in terms(seams):
        j=len(partial)
        fixed=[freq[y] for x,y in partial.items() if x in u]
        free=tuple(sorted(freq[x] for x in range(n) if x not in partial.values()))
        d=k-len(fixed)
        if d>len(free):continue
        row=subsets(free)[d]
        assert sum(row.values())==comb(n-j,d)
        extreme=sum(c for s,c in row.items() if abs(n*(s+sum(fixed))-k*sum(freq))>=observed)
        weight=Fraction((-1)**j,perm(n,j))
        den+=weight
        num+=weight*Fraction(extreme,comb(n-j,d))
    return num/den,den

def small():
    freq=[2,2,1,1,5,7]
    seams=[(0,2),(0,3),(1,3),(4,1)]
    ok=[v for v in permutations(range(6)) if all(v[a]!=b for a,b in seams)]
    for k in range(1,7):
        for w in combinations(range(6),k):
            p,d=exact(freq,seams,w)
            goal=abs(sum(freq[i] for i in w)-3*k)
            assert d==Fraction(len(ok),720)
            assert p==Fraction(sum(abs(sum(freq[v[i]] for i in w)-3*k)>=goal for v in ok),len(ok))

def main():
    start=perf_counter()
    small()
    b=load()
    seams=sorted({(s[23],s[24]) for s in b.values()})
    counts=Counter(x for s in b.values() for x in s[24:])
    freq=[counts[i] for i in range(83)]
    heads=trie(b)
    words=sorted({w for s in heads for w in (s,s[:-1])},key=len)
    sets=list(map(set,words))
    rows=[]
    for w in words:
        p,den=exact(freq,seams,w)
        raw,_=exact(freq,[],w)
        rows.append(dict(length=len(w),p=str(p),unconditional=float(raw),conditional=float(p),adjusted=min(1,float(p*10))))
    # One common injection, sampled without replacement on the used labels.
    # Bijections preserve all interior equalities. The latest d is 24, so
    # every outgoing difference at that fork is unchanged automatically.
    labels=sorted(set(x for s in b.values() for x in s[:24]))
    rng=Random(45705)
    goal=[abs(sum(freq[x] for x in s)*83-811*len(s)) for s in sets]
    mc=[0]*len(words)
    tries=accepted=0
    while accepted<99999:
        tries+=1
        g=dict(zip(labels,rng.sample(range(83),len(labels))))
        if any(g[x]==y for x,y in seams):continue
        accepted+=1
        for i,s in enumerate(sets):
            mc[i]+=abs(sum(freq[g[x]] for x in s)*83-811*len(s))>=goal[i]
    for r,v in zip(rows,mc):
        r['mc']=v/accepted
        assert abs(r['mc']-r['conditional'])<.01
        print(r)
    print(float(den),accepted/tries,tries,'seconds',perf_counter()-start)
    dump('frequency.json',dict(seams=seams,valid=str(den),draws=tries,accepted=accepted,rows=rows))
if __name__=='__main__':main()
