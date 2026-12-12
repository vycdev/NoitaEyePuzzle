"""Stress-test localization while holding exact trie and repeat sites fixed."""
import time,json
from collections import Counter
import numpy as np
from screen import read,D,S,test,edges,seed,out,mid
from power import interval
from tree import design
J=[d+s for s in S for d in D]
def sites(x):
    return {(i,j):[k for k in range(1,len(b)) if k!=j and b[k-1:k+1]==b[j-1:j+1]]
            for i,b in enumerate(x) for j in J}
def draw(levels,lengths,alpha,repeats,rng,arm):
    for attempt in range(1,1001):
        y=[[66] for _ in lengths]
        for j,groups in enumerate(levels[:25],1):
            used={}
            for g in groups:
                p=tuple(y[g[0]])
                exclude=used.setdefault(p,{p[-1]})
                force=(not arm or j in D) and rng.random()<.75
                v=[z for z in alpha if z not in exclude and (not force or mid(z)==mid(p[-1]))]
                z=v[int(rng.integers(len(v)))]
                for i in g: y[i].append(z)
                exclude.add(z)
        broken=False
        for i,b in enumerate(y):
            h=Counter(zip(b,b[1:]))
            if any(h[b[j-1],b[j]]!=1 for j in J):
                broken=True
                break
        if broken: continue
        for i,b in enumerate(y):
            forbidden={(b[j-1],b[j]) for j in J}
            copies={k:j for (a,j),where in repeats.items() if a==i for k in where}
            prescribed={k-t:b[j-t] for k,j in copies.items() for t in (0,1)}
            for j in range(26,lengths[i]):
                prev=b[-1]
                if j in prescribed:
                    z=prescribed[j]
                    if prev==z or (j not in copies and (prev,z) in forbidden):
                        broken=True
                        break
                else:
                    force=not arm and rng.random()<.75
                    v=[z for z in alpha if z!=prev and (prev,z) not in forbidden
                       and (not force or mid(prev)==mid(z))
                       and (j+1 not in prescribed or
                            (z!=prescribed[j+1] and (z,prescribed[j+1]) not in forbidden))]
                    if not v:
                        broken=True
                        break
                    z=v[int(rng.integers(len(v)))]
                b.append(z)
            if broken: break
        if not broken:
            return list(map(tuple,y)),attempt
    raise RuntimeError('packet cap')

if __name__=='__main__':
    start=time.perf_counter()
    x=read()
    repeats=sites(x)
    levels=design(x)
    lengths=list(map(len,x))
    alpha=sorted(set().union(*x))
    _,m,c=edges(x)
    result={}
    for arm in (0,1):
        counts=Counter()
        for case in range(1024):
            rng=np.random.default_rng([seed,9,arm,case])
            y,tries=draw(levels,lengths,alpha,repeats,rng,arm)
            assert all(a!=b for row in y for a,b in zip(row,row[1:]))
            assert design(y)==levels and sites(y)==repeats
            p,u,v=edges(y)
            assert np.array_equal(u,m) and np.array_equal(v,c)
            counts['draws']+=tries
            counts['max_tries']=max(counts['max_tries'],tries)
            low=False
            both=True
            for k,mask in zip('AB',(m,c)):
                a=test(p,mask,k,rng)
                low|=a['levels']==1 or a['effective']<20
                counts[k]+=a['detected']
                both &= a['detected']
                counts[k+'_t_sum']+=a['t']
            counts['both']+=both
            counts['low']+=low
            for j in range(3):
                sl=slice(5*j,5*j+5)
                z=mid(p[:,sl][m[:,sl]])
                counts[str(j-1)]+=int((z[:,0]==z[:,1]).sum())
        result[str(arm)]=dict(counts,interval=interval(counts['both'],1024))
        print(arm,result[str(arm)],flush=True)
    result['seconds']=time.perf_counter()-start
    (out/'matched.json').write_text(json.dumps(result,indent=1)+'\n')
