"""Finite permutation moments, with a second implementation using raw products."""
import csv
import hashlib
from fractions import Fraction
import itertools as it
import json
import random
import sys
import time
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
from main import A,NAMES,UNITS,OUT,inputs,plan,shuffle_masks,rng_for,dump


def moments(x, masks, parts=False):
    # All rows within a bank have the same free multiset per unit.
    f = ~masks
    v = [row[idx].astype(float) for row,idx in zip(x,f[0])]
    size = np.array([len(row) for row in v])
    assert size.min()>=2
    mu = np.array([row.mean() for row in v])
    coef = np.array([row.var(ddof=1) for row in v])
    means = np.where(masks,x,mu[:,None])
    total = means.sum(axis=1)
    norm = (x*x).sum()
    center = norm + (total**2).sum(axis=1)-(means**2).sum(axis=(1,2))
    linear = np.empty((len(masks),len(x)))
    for i,free in enumerate(f.transpose(1,0,2)):
        # P removes the mean on free sites, so P m_i is zero.
        sums = np.einsum('ij,ij->i',free,total)
        ss = np.einsum('ij,ij,ij->i',free,total,total)
        linear[:,i] = coef[i]*(ss-sums*sums/size[i])
    pair = np.empty((len(masks),len(x)*(len(x)-1)//2))
    for k,(i,j) in enumerate(it.combinations(range(len(x)),2)):
        overlap = (f[:,i]&f[:,j]).sum(axis=1)
        pair[:,k] = coef[i]*coef[j]*overlap*(1-1/size[i]-1/size[j]+overlap/(size[i]*size[j]))
    variance = 4*(linear.sum(axis=1)+pair.sum(axis=1))
    if parts:
        return means,linear*4,pair*4
    return center,variance


def raw(x,m):
    # Treat a squared sum as fixed row norms plus twice the ten random dots.
    # Compute raw products for two dots sharing one row or sharing both rows.
    first,second,den = [],[],[]
    for row,lock in zip(x,m):
        free = np.flatnonzero(~lock)
        a = row[free]
        n = len(a)
        den.append(n)
        avg = row*n
        avg[free] = sum(a)
        table = np.outer(avg,avg)*(n-1)
        table[np.ix_(free,free)] = (sum(a)**2-a@a)*n
        table[free,free] = (a@a)*n*(n-1)
        first.append(avg)
        second.append(table)
    dots = list(it.combinations(range(len(m)),2))
    d2=[n*n*(n-1) for n in den]
    e = {(i,j):Fraction(int(first[i]@first[j]),den[i]*den[j]) for i,j in dots}
    var = Fraction(0)
    for a,b in it.product(dots,repeat=2):
        common = set(a)&set(b)
        if not common:
            continue
        if a==b:
            cross = Fraction(int(np.sum(second[a[0]]*second[a[1]])),d2[a[0]]*d2[a[1]])
        else:
            i,j = set(a)^set(b)
            k=common.pop()
            cross = Fraction(int(first[i]@second[k]@first[j]),den[i]*d2[k]*den[j])
        var += cross-e[a]*e[b]
    return float(int((x*x).sum())+2*sum(e.values())),float(4*var)


def recover():
    data = json.loads((OUT/'eye.json').read_text())
    x = np.array(data['profiles'])
    masks = np.array([np.unpackbits(np.frombuffer(bytes.fromhex(s),np.uint8))[:x.size].reshape(x.shape)
                      for s in data['mask_hex']],bool)
    return x,masks


def rebuild():
    words = {s:[] for s in NAMES}
    for r in csv.DictReader(Path("data/derived/trigrams.csv").open()):
        if int(r["index"]):
            words[r["message"][0].upper()+r["message"][-1]].append(int(r["value"]))
    spans = {s:set() for s in NAMES}
    for r in json.loads(A.read_text())['rows']:
        for name,(a,b) in zip(r['bodies'],r['coordinates']):
            spans[name].update(words[name][a:b])
    x,op,end = [],[],[]
    for group in ('E1 W1 E2','W2','E3','W3','E4 W4 E5'):
        ids = group.split()
        cells = sum((words[s] for s in ids),[])
        fixed = set(sum((words[s][:24] for s in ids),[]))
        extra = set.union(*(spans[s] for s in ids))
        x.append([cells.count(i) for i in range(83)])
        op.append([i in fixed for i in range(83)])
        end.append([i in fixed|extra for i in range(83)])
    return np.array(x),np.array(op),np.array(end)


def rates(h,n):
    ci=binomtest(int(h),n).proportion_ci(.99)
    return dict(hits=int(h),n=n,p=(h+1)/(n+1),ci99=[ci.low,ci.high])


def values(x,masks):
    scale = x.shape[1]/x.sum()
    obs = (x.sum(axis=0)**2).sum()
    mean,var = moments(x,masks)
    return np.column_stack((mean*scale-x.sum(),np.sqrt(var)*scale,(obs-mean)/np.sqrt(var)))


def bank(x,op,end,n,arm):
    strata=plan(x,op,end)
    if arm=='precision':
        rng=rng_for(arm)
    else:
        r=random.Random(int.from_bytes(hashlib.sha256(b"W493|audit|0").digest(),"big"))
        blocks=[]
        for i,row in enumerate(x):
            for c in set(row):
                pool=[j for j,v in enumerate(row) if v==c and not op[i,j]]
                k=sum(end[i,j] for j in pool)
                if k:
                    blocks.append((i,pool,int(k)))
    chunks=[]
    for j in range(0,n,2048):
        b=min(n-j,2048)
        if arm=='precision':
            masks=shuffle_masks(rng,op,strata,b)
        else:
            masks=np.tile(op,(b,1,1))
            for m in masks:
                for i,pool,k in blocks:
                    m[i,r.sample(pool,k)]=True
        chunks.append(values(x,masks))
    a=np.concatenate(chunks)
    z=values(x,end[None])[0,2]
    return dict(**rates((a[:,2]<=z+1e-12).sum(),n),q=np.quantile(a,[0,.025,.05,.5,.95,.975,1],axis=0),
                mean=a.mean(axis=0),sd=a.std(axis=0))


def replay():
    import atlas
    from screen import read_eye
    w=read_eye()
    cov,_=atlas.read_masks(w)
    out=[]
    for i,m in enumerate([None,cov]):
        counts,groups=atlas.group_data(w,atlas.TRIPLES,protected=m)
        rng=rng_for("w427",i)
        chunks=[]
        for j in range(50):
            vals,ok=atlas.simulate_ranks(rng,w,counts,groups,2000,"independent",check=int(j==0),protected=m)
            assert ok.all()
            chunks.append(vals[:,0])
        a=np.concatenate(chunks)*83/1027-1027
        out.append([a.mean(),a.std(ddof=1)])
    return np.array(out)


def toy():
    x=np.array([[3,3,1,1,0,0],[3,3,0,0,1,1]])
    rawrows=json.loads((OUT/'tiny.json').read_text())['rows']
    for row in rawrows:
        lock=np.zeros_like(x,bool)
        lock[0,2]=lock[1,4]=True
        if row['labels'] is not None:
            lock[np.arange(2),row['labels']]=True
        def enum(v,m):
            for order in it.permutations(v[~m]):
                a=v.copy()
                a[~m]=order
                yield a
        allsq=np.array([sum((a+b)**2) for a,b in it.product(*(enum(*p) for p in zip(x,lock)))])
        assert len(allsq)==sum(row['counts'].values())
        for test in (raw(x,lock),np.ravel(moments(x,lock[None]))):
            np.testing.assert_allclose(test,[allsq.mean(),allsq.var()],rtol=0,atol=1e-9)
    # A full-support case makes conditional and unconditional laws coincide.
    x[1]+=1
    allsq=np.array([sum((a+b)**2) for a,b in it.product(*(enum(*p) for p in zip(x,lock)))])
    np.testing.assert_allclose(np.ravel(moments(x,lock[None])),[allsq.mean(),allsq.var()])


def main():
    t=time.perf_counter()
    toy()
    x,m=recover()
    op,end=m[:2]
    assert x[-1].min()>0
    for other in (rebuild(),inputs()):
        for a,b in zip((x,op,end),other):
            assert np.array_equal(a,b)
    for u,c,f,k in plan(x,op,end):
        assert np.all(m[1:,u,f].sum(axis=1)==k)
    est=np.vstack([values(x,m[:1]),values(x,m[1:])])
    truth=np.array([raw(x,s) for s in m])
    error=np.abs(truth-np.column_stack([np.ravel(moments(x,m[:1])),np.array(moments(x,m[1:]))]).T).max(axis=0)
    assert max(error)<1e-8,error
    sim=replay()
    delta=sim/est[:2,1,None]-est[:2,:2]/est[:2,1,None]
    assert np.all(abs(delta)<[6/np.sqrt(100000),.02])
    result=dict(error=error,original=est,original_hits=(est[2:,2]<=est[1,2]+1e-12).sum(),w427=sim)
    for arm,n in [('precision',199999),('audit',9999)]:
        result[arm]=bank(x,op,end,n,arm)
    dump("exact",result)
    result["original"]=est[:2]
    print(result,time.perf_counter()-t)


if __name__=="__main__":
    main()
