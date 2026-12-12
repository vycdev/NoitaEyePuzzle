"""Exact necessary-event probabilities with draws from all legal windows."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb, prod
import json, time, unicodedata
from pathlib import Path
from screen import L, books, OUT

# One-based heading lines, plus first excluded line.
CUTS={
'EN':[8953,9579,10353,10930,11620,12080,12616,13524,14068,14757,15559,16000,16312,16951,17468,17878,18380,18676,18934,19326,19694,19946,20267,20698,21054,21315,21872,22283,22601,22913,23515,23896,24246,24738,25295],
'FI':[6934,7568,8280,8804,9424,9868,10396,11252,11786,12530,13312,13738,14038,14646,15152,15532,16086,16388,16640,17018,17385,17641,17975,18407,18755,19027,19595,20035,20375,20743,21393,21763,22141,22569,23209]}

def parse(lang):
    path='english_pg5186' if lang=='EN' else 'finnish_pg7000'
    lines=Path('data/reference_texts/kalevala_'+path+'.txt').read_text().splitlines()
    runs=[]
    for a,b in zip(CUTS[lang],CUTS[lang][1:]):
        verse=''.join(lines[a+int(lang=='EN'):b-1])
        runs.append(''.join(c for c in unicodedata.normalize('NFC',verse).upper() if c.isalpha()))
    assert runs==books(lang)[0]
    return runs

def convolve(hist,cap,rotate):
    states={tuple(0 for _ in next(iter(hist[0]))):1}
    for panel in hist:
        acc=defaultdict(int)
        for inc,n in panel.items():
            for old,m in states.items():
                key=tuple(max(a,b) for a,b in zip(old,inc)) if rotate else tuple(min(cap,a+b) for a,b in zip(old,inc))
                acc[key]+=m*n
        states=acc
    assert sum(states.values())==prod(sum(d.values()) for d in hist)
    return states

def pass_prob(hist,h,rare,size,rotate):
    low,rem=divmod(83,size)
    # Pooled head count is one plus all internal occurrences.
    if not rotate and h in rare:
        pos=rare.index(h)
        hist=[{v[:pos]+(v[pos]-int(i!=0),)+v[pos+1:]:m for v,m in d.items()} for i,d in enumerate(hist)]
    states=convolve(hist,low+1,rotate)
    good=sum(m*comb(size-v.count(low),rem) for v,m in states.items() if min(v)>=low)
    return F(good,sum(states.values())*comb(size,rem))

def single(panels,forced,k,preferred):
    # No adjacent occurrences. Collapse over subsets of absent signs of equal weight.
    w=9*(k-1) if preferred else 1
    total=F()
    for first,j in product(range(2-int(forced)),range(k)):
        p=F(w+k-1-first*w-j,w+k-1)
        term=prod(sum(n*p**(v-int(forced)) for v,n in hist.items())/sum(hist.values()) for hist in panels)
        total+=(-1)**(first+j)*comb(k-1,j)*term
    assert 0<=total<=1
    return total

def test():
    for k,forced,preferred in product([3,4,5],[False,True],[False,True]):
        weights=[9*(k-1) if preferred else 1]+[1]*(k-1)
        n=6-2*int(forced)
        direct=sum(prod(weights[x] for x in t) for t in product(range(k),repeat=n)
                   if len(set(t)|({0} if forced else set()))==k)
        assert F(direct,sum(weights)**n)==single([{3:1}]*2,forced,k,preferred)
    hist=[Counter([(1,2),(4,1),(4,4)]),Counter([(1,2),(1,2),(2,0)])]
    for rotate in [True,False]:
        for h in 'AC':
            score=0
            for x,y in product(*(a.elements() for a in hist)):
                z=[max(a,b) if rotate else a+b-int(h==c) for a,b,c in zip(x,y,'AB')]
                for i,j in product(range(27),repeat=2):
                    if i!=j and all(v>=3+(q in (i,j)) for q,v in enumerate(z)): score+=1
            assert F(score,9*27*26)==pass_prob(hist,h,'AB',27,rotate)

def compute(lang):
    t=time.monotonic()
    runs=parse(lang)
    rare='ÈXZQJ' if lang=='EN' else 'GÖYJ'
    assert all(rare[0]*2 not in s for s in runs)
    size=len(set(''.join(runs)))
    low,rem=divmod(83,size)
    heads=Counter(''.join(s[:-135] for s in runs))
    byhead={h:[Counter() for n in L] for h in heads}
    for s in runs:
        for i,h in enumerate(s[:-97]):
            if h not in byhead: continue
            # Reuse the zero vector across all panel sizes.
            prefix=s[i:i+136]
            zero=(0,)*len(rare)
            empty=not any(c in prefix for c in rare)
            for n,d in zip(L,byhead[h]):
                if n<=len(prefix):
                    d[zero if empty else tuple(prefix.count(c,0,n) for c in rare)]+=1
    totals=Counter()
    details={}
    for h,hist in sorted(byhead.items()):
        assert sum(hist[4].values())==heads[h]
        panels=[]
        for d in hist:
            marginal=Counter()
            for v,m in d.items(): marginal[v[0]]+=m
            panels.append(marginal)
        probs={}
        for rotate in [True,False]:
            probs['rotate' if rotate else 'pooled']=pass_prob(hist,h,rare,size,rotate)
        for pref in [True,False]:
            probs['prefer_single' if pref else 'uniform_single']=sum(
                F(a,size)*single(panels,h==rare[0],k,pref) for a,k in [(size-rem,low),(rem,low+1)])
        for k,v in probs.items(): totals[k]+=v*F(heads[h],sum(heads.values()))
        details[h]=dict(starts=heads[h],**{k:float(v) for k,v in probs.items()})
    return dict(rare=rare,size=size,totals={k:float(v) for k,v in totals.items()},
                exact={k:str(v) for k,v in totals.items()},by_head=details,seconds=time.monotonic()-t)

if __name__=='__main__':
    test()
    for lang in ['EN','FI']:
        ans=compute(lang)
        print(lang,ans['totals'],ans['seconds'],flush=True)
        (OUT/(lang+'-bounds.json')).write_text(json.dumps(ans,indent=2)+'\n')
