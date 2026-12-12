"""Recompute exact Euler tail from projected states with separate data/score code."""
from exact import load,ratio,F
from itertools import product,groupby
from collections import Counter,defaultdict
from functools import lru_cache
from bisect import bisect_left,bisect_right
from pathlib import Path
import math,time,json

out=Path('results/work/W487')
def original():
    runs=[]
    for p in load():
        for _,items in groupby(enumerate(sorted(p)),key=lambda t:t[1]-t[0]):
            runs.append([p[k] for _,k in items])
    table=defaultdict(dict)
    for i,w in enumerate(runs):
        for x,m,y in zip(w,w[1:],w[2:]):
            for d in range(3):
                table[int(m,5),d].setdefault(i,[]).append((x[d]=='0',y[1]))
    return table

def variants():
    states={}
    for i,M,C in json.load(open('generated/work_W487/project.json')):
        states[i]=[]
        for sig,n in C:
            row={}
            for m,tab in zip(M,sig):
                for d,values in enumerate(tab):
                    row[m,d]=tuple((k>=5,str(k%5)) for k in values)
            states[i].append((row,n))
    return states

@lru_cache(None)
def get(tr,ts):
    return ratio(tr,ts)

def factor(cells):
    return get(tuple(sorted(x for i,L in cells.items() if i<12 for x in L)),
               tuple(sorted(x for i,L in cells.items() if i>=12 for x in L)))

def distribution(indices,keys,cofactor):
    # Enumerate these input sequences. Index the distinct table needed from
    # each input at each vertex. Fixed and varying cells share a single ratio.
    c=Counter()
    for choices in product(*(V[i] for i in indices)):
        scores=[F(1)]*3
        for key in keys:
            cells=T[key].copy()
            if key in cofactor:
                cells[11]=cofactor[key]
            for i,(row,_) in zip(indices,choices):
                if key in row:
                    cells[i]=row[key]
            scores[key[1]]*=factor(cells)
        c[tuple(scores)]+=math.prod(n for _,n in choices)
    return c

def thresholds(L,R,cut):
    # Encode comparison of a product with the observed maximum by individual
    # sorted-axis locations. No cumulative array or floating conversion.
    axes=[sorted(set(v)) for v in zip(*R)]
    maps=[{v:i for i,v in enumerate(a)} for a in axes]
    B=[(maps[0][x],maps[1][y],maps[2][z],n) for (x,y,z),n in R.items()]
    ranges=[{v:(bisect_left(a,cut/v),bisect_right(a,cut/v)) for v in set(col)}
            for a,col in zip(axes,zip(*L))]
    bounds=Counter()
    for (x,y,z),w in L.items():
        bounds[ranges[0][x],ranges[1][y],ranges[2][z]]+=w
    pattern=Counter()
    for ((a,A),(b,B1),(c,C)),w in bounds.items():
        for x,y,z,n in B:
            mask=(x>=a)+2*(y>=b)+4*(z>=c)
            strict=(x>=A or y>=B1 or z>=C)
            pattern[mask,strict]+=w*n
    return pattern

if __name__=='__main__':
    start=time.monotonic()
    V=variants()
    T=original()
    base=[math.prod(factor(t) for (_,k),t in T.items() if k==d) for d in range(3)]
    cut=max(base)
    keys=defaultdict(set)
    for i,opts in V.items():
        for key in opts[0][0]:
            if len({s[key] for s,n in opts})>1:
                keys[key].add(i)
    A={0,8,9}
    C={7,10,12}
    K1=[k for k,s in keys.items() if s&A]
    K2=[k for k,s in keys.items() if s&C]
    K3=[k for k in keys if k not in K1+K2]
    assert all(keys[k]<=A|{11} for k in K1) and all(keys[k]<=C for k in K2)
    fixed=[math.prod((factor(t) for (m,k),t in T.items() if k==d and (m,k) not in keys),start=F(1)) for d in range(3)]
    R=distribution(sorted(C),K2,{})
    cases=defaultdict(Counter)
    for state,n in V[11]:
        shared=tuple((k,state[k]) for k in K1 if k in state)
        for t,v in distribution([18],K3,state).items():
            cases[shared][tuple(x*y for x,y in zip(t,fixed))]+=n*v
    L=Counter()
    for shared,B in cases.items():
        for (x,y,z),n in distribution(sorted(A),K1,dict(shared)).items():
            for (p,q,r),v in B.items():
                L[x*p,y*q,z*r]+=n*v
    print(len(L),len(R),flush=True)
    pattern=thresholds(L,R,cut)
    # Run 4 has two orders and contributes no variable table.
    omitted=math.prod(x['orders'] for i,x in enumerate(json.load(open(out/'support.json'))['records']) if i not in V)
    stats=dict(total=sum(pattern.values())*omitted,ge=sum(v for (k,b),v in pattern.items() if k)*omitted,
               ties=sum(v for (k,b),v in pattern.items() if k and not b)*omitted,
               masks=[(pattern[k,False]+pattern[k,True])*omitted for k in range(8)])
    ref=json.load(open(out/'euler.json'))
    assert list(map(str,base))==ref['base']
    assert all(stats[k]==ref[k] for k in ['total','ge'])
    stats['seconds']=time.monotonic()-start
    print(stats)
    (out/'recount.json').write_text(json.dumps(stats,indent=2)+'\n')
