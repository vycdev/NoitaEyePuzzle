"""Test selective duplication and diffuse digit dependence on matched tries."""
import json,time
from itertools import combinations,islice
from collections import Counter
import numpy as np
from screen import read,edges,test,mid,out,D,S,seed
from tree import simulate,design

def copied(x,chosen):
    positions=[d+s for s in S for d in D]
    def mask(b):
        pairs=Counter(zip(b,b[1:]))
        return [pairs[b[j-1],b[j]]==1 for j in positions]
    goal=[keep and j not in chosen for j,keep in zip(positions,mask(x))]
    candidates=(a for a in combinations(range(32,len(x)-1),3)
                if a[1]-a[0]>=3 and a[2]-a[1]>=3)
    for count,sites in enumerate(islice(candidates,100000),1):
        y=list(x)
        for t,d in zip(sites,chosen): y[t:t+2]=x[d-1:d+1]
        if all(a!=b for a,b in zip(y,y[1:])) and mask(y)==goal: return tuple(y),count
    raise RuntimeError('site cap')

def diffuse(levels,alpha,rng):
    x=[[66] for _ in range(9)]
    for groups in levels:
        used={}
        for g in groups:
            p=tuple(x[g[0]])
            exclude=used.setdefault(p,{p[-1]})
            require=rng.random()<.75
            z=int(rng.choice([a for a in alpha if a not in exclude and
                              (not require or mid(a)==mid(p[-1]))]))
            exclude.add(z)
            for i in g: x[i].append(z)
    return list(map(tuple,x))

def assess(x,rng,counts):
    p,m,c=edges(x)
    counts['cases']+=1
    success=True; low=False
    for k,v in zip('AB',(m,c)):
        r=test(p,v,k,rng)
        counts[k]+=r['detected']
        counts[k+'_t_sum']+=r['t']
        low|=r['levels']==1 or r['effective']<20
        success &= r['detected']
    counts['both']+=success
    counts['low']+=low
    counts['retained']+=int(m[:,5:10].sum())
    return success

if __name__=='__main__':
    start=time.perf_counter()
    x=read()
    alpha=sorted(set().union(*x))
    levels=design(x)
    original=Counter(); duplicate=Counter(); local=Counter()
    changes=Counter()
    worst=0
    triples=list(combinations(D,3))
    for case in range(240):
        rng=np.random.default_rng([seed,8,0,case])
        chosen=triples[case%10]
        y=simulate(levels,alpha,rng,chosen)
        z,tries=zip(*(copied(b,chosen) for b in y))
        worst=max(worst,max(tries))
        assert design(y)==design(z)==levels
        p,m,c=edges(y)
        q,n,h=edges(z)
        assert np.array_equal(p,q)
        m[:,[5+D.index(d) for d in chosen]]=False
        assert np.array_equal(m,n)
        a=assess(y,rng,original)
        b=assess(z,rng,duplicate)
        changes[str((a,b))]+=1
    for case in range(240):
        rng=np.random.default_rng([seed,8,1,case])
        y=diffuse(levels,alpha,rng)
        assert design(y)==levels
        assess(y,rng,local)
    result=dict(original=original,duplicate=duplicate,diffuse=local,changes=changes,
                max_tries=worst,seconds=time.perf_counter()-start)
    print(result)
    (out/'confounds.json').write_text(json.dumps(result,indent=1)+'\n')
