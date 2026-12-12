"""Conditional sampling of individual covered cells matched by panel."""
from collections import Counter
import hashlib
import itertools as it
import math
import random
import time
import numpy as np
from main import plan,rng_for,shuffle_masks,dump,UNITS
from exact import recover,values,rates
from refined import panels
from stress import plant


def coefficient(groups,target,complement):
    # Each entry in groups lists the panel of each occurrence of a locked name.
    if complement:
        target=tuple(sum(row.count(i) for row in groups)-v for i,v in enumerate(target))
    if min(target)<0:
        return 0
    a=Counter({(0,)*len(target):1})
    for row in groups:
        if complement:
            choices=[()]+([(i,) for i in row] if len(row)>1 else [])
        else:
            choices=[s for k in range(1,len(row)+1) for s in it.combinations(row,k)]
        b=Counter()
        for indices in choices:
            delta=tuple(indices.count(i) for i in range(len(target)))
            for key,number in a.items():
                to=tuple(j+d for j,d in zip(key,delta))
                if all(t<=v for t,v in zip(to,target)):
                    b[to]+=number
        a=b
    return a[target]


def tiny():
    slots=[[0,1,1,3],[0,2,4,5]]
    out=Counter(frozenset(a+b) for a,b in it.product(*(it.combinations(s,2) for s in slots)))
    for n in range(7):
        for labels in it.combinations(range(6),n):
            g=[tuple(j for j,s in enumerate(slots) for k in s if k==v) for v in labels]
            assert coefficient(g,(2,2),True)==coefficient(g,(2,2),False)==out[frozenset(labels)]


def options(x,op,end,w,s):
    blocks=[b for b in plan(x,op,end) if 0<b[-1]<len(b[2])]
    info=[]
    choices={}
    for u in (0,2,4):
        panels_u=UNITS[u]
        strata=[b for b in blocks if b[0]==u]
        pool=set(it.chain.from_iterable(f for _,_,f,_ in strata))
        targets=tuple(sum(w[j][k] in pool for k in s[j]) for j in panels_u)
        slots={v:tuple(i for i,j in enumerate(panels_u) for q in w[j] if v==q) for v in pool}
        if u==2:
            k1,k2=[b[-1] for b in strata]
            t=targets[0]-k1-k2
            per=math.comb(k2,t)*2**(k2-t)
            size=math.prod(math.comb(len(f),k) for _,_,f,k in strata)
            g=[slots[v] for v in pool if end[u,v]]
            assert per==coefficient(g,targets,True)==coefficient(g,targets,False)
            info.append(dict(u=u,target=targets,distinct=size,n=size*per,per=per))
            choices[u]=strata
            continue
        masks=[]
        weights=[]
        memo={}
        for selection in it.product(*(it.combinations(f,k) for _,_,f,k in strata)):
            lock=end[u].copy()
            lock[list(pool)]=False
            ids=list(it.chain.from_iterable(selection))
            lock[ids]=True
            key=tuple(sorted(slots[v] for v in ids))
            if key not in memo:
                a=coefficient(key,targets,True)
                assert a==coefficient(key,targets,False)
                memo[key]=a
            if memo[key]:
                weights.append(memo[key])
                masks.append(lock)
        weights=np.array(weights)
        masks=np.stack(masks)
        info.append(dict(u=u,target=targets,distinct=len(masks),n=weights.sum(),
                         actual=weights[(masks==end[u]).all(axis=1)].sum(),
                         effective=1/np.sum((weights/weights.sum())**2)))
        assert info[-1]['actual']>0
        choices[u]=(masks,weights)
    return choices,info


def draw(choices,end,rng,n):
    if isinstance(rng,random.Random):
        m=np.tile(end,(n,1,1))
        for row in m:
            for u,c,f,k in choices[2]:
                row[u,f]=False
                row[u,rng.sample(list(f),k)]=True
        for u in (0,4):
            masks,weights=choices[u]
            m[:,u]=masks[rng.choices(range(len(weights)),weights=list(map(int,weights)),k=n)]
    else:
        base=end.copy()
        for u,_,f,_ in choices[2]:
            base[u,f]=False
        m=shuffle_masks(rng,base,choices[2],n)
        for u in (0,4):
            masks,weights=choices[u]
            m[:,u]=masks[np.searchsorted(weights.cumsum(),rng.integers(weights.sum(),size=n),side='right')]
    return m


def bank(x,op,end,choices,replay=False):
    if replay:
        rng=random.Random(int.from_bytes(hashlib.sha256(b"W493|cells-replay|0").digest(),"big"))
        n=19999
    else:
        rng=rng_for("cells")
        n=199999
    seen=set()
    z=values(x,end[None])[0,2]
    allz=[]
    for j in range(0,n,2048):
        b=min(n-j,2048)
        m=draw(choices,end,rng,b)
        assert np.all(m[:,op])
        for u,c,f,k in plan(x,op,end):
            assert np.all(m[:,u,f].sum(axis=1)==k)
        seen.update(r.tobytes() for r in np.packbits(m.reshape(b,-1),axis=1))
        allz.extend(values(x,m)[:,2])
    return dict(**rates((np.array(allz)<=z+1e-10).sum(),n),distinct=len(seen),
                q=np.quantile(allz,[.025,.5,.975]))


def controls(x,op,end,w,choices):
    result={}
    for arm in ['cells-null','high','variable']:
        calls=[]
        ranks=[]
        for i in range(24):
            rng=rng_for(arm,i)
            if arm=='cells-null':
                a=x
                m=draw(choices,end,rng,100)
                start=op
            else:
                a,start,actual,_,inv=plant(rng,arm,x,op,end,w)
                m=np.concatenate(([actual],np.take_along_axis(draw(choices,end,rng,99),inv[None],axis=2)))
            assert len(set(t.tobytes() for t in m))==100
            z=values(a,m)[:,2]
            k=int((z<=z[0]+1e-10).sum())
            ranks.append(k)
            calls.append(int(k<=5 and values(a,start[None])[0,2]>z[0]))
        result[arm]=dict(ranks=ranks,calls=sum(calls))
    return result


if __name__=="__main__":
    t=time.perf_counter()
    tiny()
    x,m=recover()
    op,end=m[:2]
    w,s=panels()
    choices,info=options(x,op,end,w,s)
    a,b=[bank(x,op,end,choices,replay) for replay in (False,True)]
    delta=abs(a['p']-b['p'])/math.sqrt(sum(r['p']*(1-r['p'])/r['n'] for r in (a,b)))
    assert delta<6
    result=dict(info=info,main=a,replay=b,se=delta,controls=controls(x,op,end,w,choices))
    dump("cells",result)
    print(result,time.perf_counter()-t)
