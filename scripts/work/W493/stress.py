"""Profile stress using transported opening and atlas membership."""
import itertools as it
import time
import numpy as np
from main import UNITS,dump,rng_for,shuffle_masks,plan
from exact import recover,values,raw
from geometry import eligible
from refined import panels,refine


def plant(rng,arm,x,op,end,words):
    inv=[]
    for i,row in enumerate(x):
        if arm=="independent":
            inv.append(rng.permutation(len(row)))
            continue
        cand=np.flatnonzero(~op[i] & (end[i] if i in (0,2,4) else True))
        if arm=="variable" and i==2:
            high=np.r_[cand[row[cand]==2],rng.choice(cand[row[cand]==1])]
        else:
            order=rng.permutation(cand)
            high=order[np.argsort(-row[order],kind="stable")[:6]]
            assert min(row[high])>=max(row[np.setdiff1d(cand,high)])
        assert len(high)==6
        inv.append(np.r_[rng.permutation(high),rng.permutation(np.setdiff1d(np.arange(83),high))])
    inv=np.stack(inv)
    x1,op1,end1=[np.take_along_axis(a,inv,axis=1) for a in (x,op,end)]
    w=[np.argsort(inv[i])[words[j]] for i,g in enumerate(UNITS) for j in g]
    if arm!="independent":
        assert not op1[:,:6].any() and end1[[0,2,4],:6].all()
        if arm=="variable":
            assert sorted(x1[2,:6])==[1,2,2,2,2,2]
    return x1,op1,end1,w,inv


def assess(case,rng,x,op,end,w,inv,geometry,weights):
    opening=values(x,op[None])[0,2]
    atlas=values(x,end[None])[0,2]
    if case==0:
        for m,v in [(op,opening),(end,atlas)]:
            mu,var=raw(x,m)
            assert abs(((x.sum(0)**2).sum()-mu)/np.sqrt(var)-v)<1e-10
    ranks=[]
    counts=[]
    calls=[]
    for i in range(5):
        if i==4:
            m=np.take_along_axis(geometry,inv[None],axis=2)
            assert np.any((m==end).all(axis=(1,2)))
            p=weights[values(x,m)[:,2]<=atlas+1e-10].sum()/weights.sum()
            distinct=len(m)
        else:
            blocks=refine(x,op,end,w,i) if i else plan(x,op,end)
            m=shuffle_masks(rng,op,blocks,99)
            p=(1+np.sum(values(x,m)[:,2]<=atlas+1e-10))/100
            distinct=len(set(row.tobytes() for row in [end,*m]))
        calls.append(int(distinct>=100 and opening>atlas and p<=.05))
        ranks.append(p)
        counts.append(distinct)
    return dict(z=[opening,atlas],p=ranks,distinct=counts,calls=calls)


if __name__=="__main__":
    t=time.perf_counter()
    x,m=recover()
    op,end=m[:2]
    words,s=panels()
    choices,weights,_=eligible(x,op,end,words,s,False)
    geometry=np.array(list(it.product(*choices)))
    mult=np.array([np.prod(q) for q in it.product(*weights)])
    results={}
    for arm in ('high','variable','independent'):
        rows=[]
        for case in range(24):
            rng=rng_for(arm,case)
            rows.append(assess(case,rng,*plant(rng,arm,x,op,end,words),geometry,mult))
        results[arm]=dict(rows=rows,calls=np.sum([r['calls'] for r in rows],axis=0),
                          shortage=np.sum(np.array([r['distinct'] for r in rows])<100,axis=0),
                          median=np.median([r['p'] for r in rows],axis=0))
        print(arm,results[arm]['calls'],results[arm]['shortage'],results[arm]['median'])
    dump("stress",results)
    print(time.perf_counter()-t)
