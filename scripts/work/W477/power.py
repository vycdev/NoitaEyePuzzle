"""Sensitivity on independent shared-prefix trees."""
import math,json,time
from collections import Counter
import numpy as np
from screen import D,mid,test,edges,read,out,seed
from tree import design

def packet(levels,alpha,rng,arm):
    y=[[66] for _ in range(9)]
    offset=int(rng.integers(1,5)) if arm=='offset' else 0
    forced=0
    for j,groups in enumerate(levels,1):
        used={}
        parent=Counter(tuple(y[g[0]]) for g in groups)
        for g in groups:
            p=tuple(y[g[0]])
            exclude=used.setdefault(p,{p[-1]})
            require=False
            if j in D:
                if arm=='fork': require=parent[p]>1
                elif arm=='offset': require=True
                else: require=rng.random()<arm
            target=(mid(p[-1])+offset)%5
            v=[z for z in alpha if z not in exclude and (not require or mid(z)==target)]
            z=v[int(rng.integers(len(v)))]
            if require:
                assert mid(z)==target
                forced+=len(g)
            exclude.add(z)
            for i in g: y[i].append(z)
    assert forced==25 if arm=='fork' else forced==45 if arm=='offset' else True
    assert design(list(map(tuple,y)))==levels
    return list(map(tuple,y)),offset

def interval(k,n):
    z=1.959963984540054
    a=k/n
    b=z*math.sqrt(a*(1-a)/n+z*z/(4*n*n))
    return [(a+z*z/(2*n)+s*b)/(1+z*z/n) for s in (-1,1)]

if __name__=='__main__':
    start=time.perf_counter()
    x=read()
    levels=design(x)
    alpha=sorted(set().union(*x))
    result={}
    for idx,arm in enumerate([0,.25,.5,.75,'fork','offset']):
        counts=Counter()
        for case in range(512):
            rng=np.random.default_rng([seed,4,idx,case])
            y,offset=packet(levels,alpha,rng,arm)
            p,m,c=edges(y)
            z=mid(p[:,5:10][m[:,5:10]])
            counts['matches']+=int(((z[:,1]-z[:,0])%5==offset).sum())
            counts['votes']+=len(z)
            ok=True
            for k,mask in zip('AB',[m,c]):
                r=test(p,mask,k,rng)
                low=r['effective']<20 or r['levels']==1
                counts[k+'low']+=low
                counts[k+'sign']+=not low and r['t']<=1e-10
                counts[k+'tail']+=not low and r['t']>1e-10 and r['p']>.05
                counts[k]+=r['detected']
                ok=ok and r['detected']
            counts['both']+=ok
        for k in 'AB':
            assert sum(counts[k+f] for f in ('','low','sign','tail'))==512
        result[str(arm)]=dict(counts,interval=interval(counts['both'],512))
        print(arm,result[str(arm)],flush=True)
        result['seconds']=time.perf_counter()-start
        (out/'power.json').write_text(json.dumps(result,indent=1)+'\n')
