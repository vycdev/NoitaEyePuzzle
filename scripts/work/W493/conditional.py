"""Rejection sampling from opening-held permutations conditional on exact pooled dispersion."""
from collections import Counter,defaultdict
import itertools as it
import time
import numpy as np
from main import plan,rng_for,dump,UNITS
from exact import recover,moments,values,raw,rates
from localize import holm
from refined import panels


def orbit():
    x=np.array([[3,3,1,1,0,0],[3,3,0,0,1,1]])
    groups=defaultdict(Counter)
    for p,q in it.product(it.permutations([0,1,3,4,5]),it.permutations([0,1,2,3,5])):
        y=x.copy()
        p1=[*p[:2],2,*p[2:]]
        q1=[*q[:4],4,*q[4:]]
        y[0]=x[0,p1]
        y[1]=x[1,q1]
        groups[y.tobytes()][(p1.index(0),q1.index(0))]+=1
    assert len(groups)==900 and all(len(c)==4 and set(c.values())=={4} for c in groups.values())


def transported(arm,x,op,n):
    rng=rng_for(arm)
    target=(x.sum(axis=0)**2).sum()
    seen=0
    hits=[]
    free=[np.flatnonzero(~row) for row in op]
    base=(x*op).sum(axis=0).astype(np.int16)
    while len(hits)<n and seen<12000000:
        b=4000
        pool=np.tile(base,(b,1))
        orders=[]
        good=np.ones(b,bool)
        for u,f in enumerate(free):
            if arm=='fixed-score':
                perm=rng.permuted(np.tile(f.astype(np.int16),(b,1)),axis=1)
            else:
                keys=rng.random((b,len(f)))
                order=np.argsort(keys,axis=1)
                sorted_keys=np.take_along_axis(keys,order,axis=1)
                good&=(sorted_keys[:,:-1]!=sorted_keys[:,1:]).all(axis=1)
                perm=f[order]
            orders.append(perm)
            pool[:,f]+=x[u,perm]
        valid=np.flatnonzero(good&((pool.astype(np.int32)**2).sum(axis=1)==target))
        for j in valid:
            row=np.tile(np.arange(83),(5,1))
            for u,f in enumerate(free):
                row[u,f]=orders[u][j]
            hits.append(row)
            if len(hits)==n:
                return np.stack(hits),seen+int(j)+1
        seen+=b
    raise RuntimeError("cap")


def statistics(x,op,end,perms):
    words,spans=panels()
    target=(x.sum(axis=0)**2).sum()
    y=np.take_along_axis(x[None],perms,axis=2)
    locked=np.take_along_axis(end[None],perms,axis=2)
    assert np.all(perms[:,op]==np.broadcast_to(np.arange(83),op.shape)[op])
    assert np.all((x*x).sum()+2*sum((y[:,i]*y[:,j]).sum(1) for i,j in it.combinations(range(5),2))==target)
    start=values(x,op[None])[0,2]
    base,_,_=moments(x,end[None],parts=True)
    avg=base.copy()
    for u,c,f,k in plan(x,op,end):
        avg[0,u,f]=base[0,u,f].mean()
    mu=np.take_along_axis(base,perms,axis=2)
    expected=np.take_along_axis(avg,perms,axis=2)
    inc=2*83/1027*sum((mu[:,i]*mu[:,j]-expected[:,i]*expected[:,j]).sum(axis=1)
                     for i,j in it.combinations(range(5),2))
    drops=[]
    for j,(profile,mask) in enumerate(zip(y,locked)):
        center,var=moments(profile,mask[None])
        if j<25:
            np.testing.assert_allclose(raw(profile,mask),[center[0],var[0]],rtol=0,atol=1e-8)
            for u,g in enumerate(UNITS):
                mapping=np.argsort(perms[j,u])
                cells=[]
                seen=set()
                for i in g:
                    p=mapping[words[i]]
                    assert (p[:24]==words[i][:24]).all()
                    seen.update(p[:24])
                    seen.update(p[list(spans[i])])
                    cells.extend(p)
                assert np.array_equal(np.bincount(cells,minlength=83),profile[u])
                assert seen==set(np.flatnonzero(mask[u]))
        drops.append(start-(target-center[0])/np.sqrt(var[0]))
    return np.column_stack((drops,inc))


def compare(arm,x,op,end):
    p,n=transported(arm,x,op,1999)
    stats=statistics(x,op,end,np.concatenate(([np.tile(np.arange(83),(5,1))],p)))
    rows=[]
    for actual,*vals in stats.T:
        a=np.array(vals)
        rows.append(dict(actual=actual,mean=a.mean(),sd=a.std(),q=np.quantile(a,[.025,.5,.975]),
                         **rates((a>=actual-1e-10).sum(),len(a))))
    holm(rows)
    return dict(n=n,rows=rows)


if __name__=="__main__":
    start=time.perf_counter()
    orbit()
    x,m=recover()
    a,b=[compare(arm,x,*m[:2]) for arm in ('fixed-score','fixed-audit')]
    ps=np.array([[1999/d["n"]]+[v["p"] for v in d["rows"]] for d in (a,b)])
    ns=np.array([[d["n"],1999,1999] for d in (a,b)])
    se=abs(ps[0]-ps[1])/np.sqrt((ps*(1-ps)/ns).sum(axis=0))
    assert np.all(se<6)
    dump('conditional',dict(primary=a,replay=b,se=se))
    print(a,b,se,time.perf_counter()-start)
