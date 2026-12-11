"""Exact expected multiplicity of a marked word under a no-double histogram shuffle."""
from collections import Counter
from functools import lru_cache
from fractions import Fraction
from itertools import product
from math import comb, factorial, perm
from time import perf_counter
from screen import load, trie, dump, clean

@lru_cache(None)
def run_poly(profile):
    # For c identical ordinary letters, contract c-r of the c-1 ordered
    # bonds. Scale by c! so each coefficient is integral.
    p={0:1}
    for c in profile:
        q=Counter()
        for r in range(1,c+1):
            term=(-1)**(c-r)*comb(c-1,r-1)*perm(c,c-r)
            for s,k in p.items():q[s+r]+=k*term
        p=dict(q)
    return p

@lru_cache(None)
def avoid(g,special,edges):
    # g ordinary runs. Positions immediately after the fixed seam, before
    # the marker and after it have forbidden values. Some coincide.
    a=edges[0]
    if len(edges)==1:
        cases=[(1,[(0,a)] if g else [])]
    else:
        _,l,r=edges
        cases=[]
        if a!=l:cases.append((1,[(0,r)] if g else []))
        if g:cases.append((1,[(0,a),(0,l)]+([(1,r)] if g>1 else [])))
        if g>=2:cases.append((1,[(0,a),(g-1,l)]))
        if g>=3:cases.append((g-2,[(0,a),(1,l),(2,r)]))
    total=0
    for mult,rules in cases:
        for mask in range(1<<len(rules)):
            fixed={}
            sign=1
            for i,(pos,x) in enumerate(rules):
                if mask>>i&1:
                    if fixed.setdefault(pos,x)!=x:sign=0
                    sign=-sign
            n=mult*sign*factorial(g-len(fixed))
            for x,c in Counter(fixed.values()).items():n*=perm(special[x],c)
            total+=n
    return total

@lru_cache(None)
def packed(profile,counts,edges):
    p=run_poly(profile)
    denom=1
    for c in profile+counts:denom*=factorial(c)
    total=0
    for r in product(*(range(1,c+1) if c else [0] for c in counts)):
        factor=1
        for c,h in zip(counts,r):
            if c:factor*=(-1)**(c-h)*comb(c-1,h-1)*perm(c,c-h)
        total+=factor*sum(k*avoid(s+sum(r),r,edges) for s,k in p.items())
    assert total>=0 and total%denom==0
    return total//denom

def count(hist,*edges):
    index={}
    e=tuple(index.setdefault(x,len(index)) for x in edges)
    return packed(tuple(sorted(c for x,c in hist.items() if x not in index and c)),
                  tuple(hist[x] for x in index),e)

def marked(hist,a,w):
    if not clean(w):return 0
    h=hist.copy()
    h.subtract(w)
    total=0
    if min(h.values(),default=0)>=0:
        total=count(h,a,w[0],w[-1])
    if w[0]==a:
        h[a]+=1
        if min(h.values(),default=0)>=0:total+=count(h,w[-1])
    return total

def verify():
    cases=0
    for n in range(7):
        groups=Counter()
        occ=Counter()
        for t in product(range(3),repeat=n):
            h=tuple(sorted(t))
            if not clean((0,)+t):
                groups[h]+=0
                continue
            groups[h]+=1
            seq=(0,)+t
            for i in range(len(seq)):
                for j in range(i+1,min(i+4,len(seq))+1):occ[h,seq[i:j]]+=1
        for h,v in groups.items():
            hist=Counter(h)
            assert count(hist,0)==v
            for size in range(1,5):
                for w in product(range(3),repeat=size):
                    assert marked(hist,0,w)==occ[h,w],(hist,w,occ[h,w])
                    cases+=1
    return cases

def signature(w):
    d={}
    return tuple(d.setdefault(x,len(d)) for x in w)

def main():
    start=perf_counter()
    cases=verify()
    b=load()
    heads=trie(b)
    mainwords={s for h in heads for s in (h,h[:-1])}
    fragments={s[i:j] for s in heads for i in range(len(s)) for j in range(i+5,len(s)+1)}
    tails=[b[k][24:] for k in ('W2','W3')]
    den=[count(Counter(t[1:]),t[0]) for t in tails]
    pairs={}
    for n in range(1,25):
        x,y=[Counter(t[i:i+n] for i in range(len(t)-n+1)) for t in tails]
        matches=Counter()
        for v in x.keys()&y.keys():matches[signature(v)]+=x[v]*y[v]
        pairs[n]=matches
    out=[]
    for w in sorted(mainwords|fragments,key=lambda s:(len(s),s)):
        nums=[marked(Counter(t[1:]),t[0],w) for t in tails]
        coeff=pairs[len(w)][signature(w)]
        out.append(dict(word=list(w),registered=w in mainwords,marked=list(map(str,nums)),
                     means=[a/c for a,c in zip(nums,den)],pair_count=coeff))
    summary=[]
    for kind in ('registered','fragments'):
        subset=[r for r in out if len(r['word'])>=5 and (kind=='fragments' or r['registered'])]
        p=sum(Fraction(int(r['marked'][0])*int(r['marked'][1]),den[0]*den[1]) for r in subset)
        q=sum(Fraction(r['pair_count'],perm(83,len(set(r['word'])))) for r in subset)
        item=dict(menu=kind,n=len(subset),possible=[sum(int(r['marked'][i])>0 for r in subset) for i in range(2)],
                  both=sum(all(map(int,r['marked'])) for r in subset),expected=str(p),approx=float(p),permuted=str(q))
        summary.append(item)
        print(item)
    print(cases,'tiny checks',[(len(r['word']),r['means'],r['pair_count']) for r in out if r['registered']])
    dump('capacity.json',dict(tiny=cases,denominators=list(map(str,den)),summary=summary,words=out))
    print('seconds',perf_counter()-start)
if __name__=='__main__':main()
