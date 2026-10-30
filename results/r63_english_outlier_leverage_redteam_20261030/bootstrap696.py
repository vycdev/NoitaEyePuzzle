"""Stratified paired-block multiplicities; fixed book pointwise rank intervals."""
import numpy as np
from collections import defaultdict
SEED=66820261030

def draws(blocks,reps=2000,seed=SEED):
    # Explicit order: lexicographic (language, numeric book), then ascending trial;
    # draw-major followed by group-major, with PCG64 from default_rng.
    groups=defaultdict(list)
    for i,b in enumerate(blocks):groups[b['language'],b['book']].append(i)
    groups={k:sorted(v,key=lambda i:blocks[i]['trial']) for k,v in sorted(groups.items())}
    rng=np.random.default_rng(seed);m=np.zeros((reps,len(blocks)),dtype=np.uint16)
    for r in range(reps):
        for key,ix in groups.items():
            sample=rng.integers(0,len(ix),size=len(ix))
            m[r,ix]=np.bincount(sample,minlength=len(ix))
    return m,list(groups)

def q_draws(m,blocks,scope,arm,corner,deleted,law):
    eligible=np.array([(scope=='all' or b['language']==scope) and b['book']!=deleted for b in blocks])
    langbooks={l:len({b['book'] for b in blocks if b['language']==l and b['book']!=deleted}) for l in ('en','fi')}
    counts={(l,k):sum(b['language']==l and b['book']==k for b in blocks) for l in ('en','fi') for k in {b['book'] for b in blocks if b['language']==l}}
    weight=np.array([1.0 if law=='allocation' else 1/((2 if scope=='all' else 1)*langbooks[b['language']]*counts[b['language'],b['book']]) if eligible[i] else 0 for i,b in enumerate(blocks)])
    target=32.51 if arm=='R_6_3' else -.025
    values=[b[arm]['value'] for b in blocks]
    selected=np.array([eligible[i] and (not corner or b[arm]['corner']) and values[i] is not None for i,b in enumerate(blocks)])
    less=np.array([selected[i] and values[i]<target for i in range(len(blocks))]);tie=np.array([selected[i] and values[i]==target for i in range(len(blocks))])
    denominator=m@(weight*selected);numerator=m@(weight*(less+tie/2))
    return np.divide(numerator,denominator,out=np.full(len(m),np.nan),where=denominator!=0)

def interval(q):
    finite=np.sort(q[~np.isnan(q)]);n=len(finite)
    return {'undefined':len(q)-n,'n':n,'band':None if not n else [float(finite[max(0,int(np.ceil(.025*n))-1)]),float(finite[max(0,int(np.ceil(.975*n))-1)])]}
