"""Optimistic replicated order power on N-like inventories, with exact conditional tails."""
import itertools as it
from collections import Counter
from functools import lru_cache
from fractions import Fraction
from math import comb
import time,json
import screen as s
import opportunity as o
from profiles import convolve
from replay import dp


def describe(b,sides):
    eligible={}
    for k in o.KEYS:
        x,y=s.filters(b,sides[k])
        u,v=[Counter(t for i,t in seq) for seq in (x,y)]
        if min(len(x),len(y))>=3 and sum((u&v).values())>=2:
            eligible[k]=(x,y)
    if 'P08R' not in eligible or len(eligible)<2: return {}
    group={ (p,i):j for j,(p,idx) in enumerate(s.strata(b,sides)) for i in idx }
    used=set()
    pairs={}
    for k,(x,y) in eligible.items():
        both=sorted({v for i,v in x}&{v for i,v in y})
        configs=[]
        for (p,idx),seq in zip(sides[k][0],(x,y)):
            labels=[group[p,i] for i,v in seq]
            assert used.isdisjoint(labels)
            used.update(labels)
            groups=[]
            for g in sorted(set(labels)):
                cells=tuple(j for j,t in enumerate(labels) if t==g)
                vals=tuple(sorted(both.index(seq[j][1]) for j in cells if seq[j][1] in both))
                if vals: groups.append((cells,vals))
            configs.append(tuple(groups))
        pairs[k]=tuple(configs)
    return pairs


@lru_cache(None)
def forms(config):
    # A missing private cell keeps a break, even if its stratum cannot move.
    forms=Counter()
    def visit(i,pairs):
        if i==len(config):
            path=[]
            prev=None
            for j,v in sorted(pairs):
                if prev is not None and j!=prev+1: path.append(-1)
                path.append(v)
                prev=j
            forms[tuple(path)]+=1
            return
        slots,letters=config[i]
        for ix in it.combinations(slots,len(letters)):
            for perm in perms(letters):
                visit(i+1,pairs+list(zip(ix,perm)))
    visit(0,[])
    return forms


@lru_cache(None)
def perms(letters):
    return sorted(set(it.permutations(letters)))


@lru_cache(None)
def dist(a,b):
    hist=Counter()
    for y,m in forms(b).items():
        z=tuple(-2 if v==-1 else v for v in y)
        for x,n in forms(a).items():
            l,d=s.score(x,z)
            hist[l-d]+=m*n
    return hist


def brute(config,blank):
    words=[]
    n=max(max(ix) for ix,vs in config)+1
    for vals in it.product(*(perms(vs+(blank,)*(len(ix)-len(vs))) for ix,vs in config)):
        x=[blank]*n
        for (ix,_),v in zip(config,vals):
            for j,t in zip(ix,v): x[j]=t
        words.append(x)
    return words


def check():
    configs=[(((0,2,4),(0,1)),((1,3),(0,))),(((0,1,2,3),(0,1,1)),),
             (((0,1,2,3,4),(0,0,1,2)),),(((1,3),(2,)),((0,2),(1,)))]
    for x,y in it.product(configs,repeat=2):
        c=Counter()
        for u,v in it.product(brute(x,-1),brute(y,-2)):
            l,d=dp(u,v)
            c[l-d]+=1
        assert dist(x,y)==c


@lru_cache(None)
def binomial(p):
    p=float(p)
    return sum(comb(999,i)*p**i*(1-p)**(999-i) for i in range(50))


if __name__=='__main__':
    start=time.monotonic()
    check()
    b=s.inputs()
    free,sides,dup=s.design(b)
    hist=Counter()
    examples={}
    for i in range(50000):
        z=s.shuffle_N(b,free,s.rng('opportunity',i))
        pairs=describe(z,sides)
        if not pairs: continue
        scores={k:dist(*c) for k,c in pairs.items()}
        if not s.replicate([k for k,h in scores.items() if max(h)>0],sides):
            hist[None]+=1
            continue
        tot=Counter({0:1})
        for h in scores.values(): tot=convolve(tot,h)
        p=Fraction(tot[max(tot)],sum(tot.values()))
        hist[p]+=1
        example=dict(case=i,profiles=pairs,hist=scores,total=tot,p=str(p))
        if not examples or p<min(examples): examples[p]=example
    assert sum(hist.values())==1790
    out=dict(impossible=hist[None],p05=sum(n for p,n in hist.items() if p and p<=Fraction(1,20)),
             p025=sum(n for p,n in hist.items() if p and p<=Fraction(1,40)),
             expected_999=sum(n*binomial(p) for p,n in hist.items() if p),
             best=examples[min(examples)],probs={str(p):n for p,n in hist.items()})
    print({k:v for k,v in out.items() if k!='probs'},dist.cache_info(),time.monotonic()-start)
    (s.OUT/'ceiling.json').write_text(json.dumps(out,indent=1)+'\n')
