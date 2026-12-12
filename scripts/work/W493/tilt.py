"""Power under fixed count profiles and biased placement in variable strata."""
import itertools as it
import json
import time
import numpy as np
from scipy.stats import binomtest
from main import rng_for,dump,OUT,plan,shuffle_masks
from exact import recover,moments,values
from crossed import simulate


def polynomial(b,k,beta):
    # Coefficients and derivatives of prod_i (1 + t exp(beta b_i)).
    a=np.zeros((len(b)+1,k+1))
    a[:,0]=1
    d=np.zeros_like(a)
    for i,v in enumerate(b):
        w=np.exp(beta*v)
        a[i+1,1:]=a[i,1:]+w*a[i,:-1]
        d[i+1,1:]=d[i,1:]+w*(v*a[i,:-1]+d[i,:-1])
    return a,d[-1,-1]/a[-1,-1]


def blocks_for(x,op,end):
    mean=moments(x,end[None],parts=True)[0][0]
    strata=plan(x,op,end)
    for u,c,f,k in strata:
        mean[u,f]=mean[u,f].mean()
    blocks=[]
    for u,c,f,k in strata:
        if not 0<k<len(f):
            continue
        b=(c-x[u,~end[u]].mean())*(mean.sum(0)-mean[u])[f]
        b-=b.mean()
        candidates=np.array(list(it.combinations(range(len(f)),k)))
        score=b[candidates].sum(axis=1)
        assert np.isclose(score.var(),b.var(ddof=1)*k*(1-k/len(f)))
        blocks.append((u,f,k,b,candidates,score))
    return blocks


def generate(rng,end,blocks,beta,n,audit):
    masks=np.tile(end,(n,1,1))
    expectation=0.
    for u,f,k,b,candidates,score in blocks:
        a,mu=polynomial(b,k,beta)
        weights=np.exp(beta*score)
        assert np.isclose(a[-1,-1],weights.sum(),atol=1e-8,rtol=1e-10)
        assert np.isclose(mu,weights@score/weights.sum(),atol=1e-10,rtol=1e-10)
        expectation+=mu
        masks[:,u,f]=False
        if not audit:
            idx=rng.choice(len(candidates),size=n,p=weights/weights.sum())
            masks[np.arange(n)[:,None],u,f[candidates[idx]]]=True
        else:
            left=np.full(n,k)
            for i in range(len(f),0,-1):
                chance=1-a[i-1,left]/a[i,left]
                include=rng.random(n)<chance
                masks[include,u,f[i-1]]=True
                left-=include
            assert np.all(left==0)
        assert np.all(masks[:,u,f].sum(axis=1)==k)
    return masks,expectation


def summary(a):
    hits=int(sum(a))
    return dict(hits=hits,n=len(a),ci99=list(binomtest(hits,len(a)).proportion_ci(.99)))


def run(x,op,end,blocks,sd,index,strength):
    rng=rng_for("tilt",index)
    beta=strength/sd
    cases,expected=generate(rng,end,blocks,beta,240,False)
    strata=plan(x,op,end)
    obs=(x.sum(0)**2).sum()*83/1027-1027
    z0=values(x,op[None])[0,2]
    records=[]
    for j,case in enumerate(cases):
        masks=np.concatenate(([case],shuffle_masks(rng,op,strata,99)))
        assert len(set(m.tobytes() for m in masks))==100
        z=values(x,masks)[:,2]
        draws=np.array([simulate(x,m,rng,j==0 and k<=1,draws=99)
                        for k,m in enumerate([op,*masks])])
        assert (draws.std(axis=1)>0).all()
        sample=(obs-draws.mean(axis=1))/draws.std(axis=1,ddof=1)
        r=int((sample[1:]<=sample[1]+1e-12).sum())
        exact=int((z<=z[0]+1e-12).sum())
        records.append([r,exact,int(sample[0]>sample[1]),int(z0>z[0])])
    a=np.array(records)
    calls=(a[:,:2]<=5)&(a[:,2:]>0)
    audit,_=generate(rng_for("tilt-check",index),end,blocks,beta,1999,True)
    cut=json.loads((OUT/'exact.json').read_text())['precision']['q'][2][2]
    checked=summary(values(x,audit)[:,2]<=min(z0,cut))
    return dict(strength=strength,beta=beta,expected_linear_sd=expected/sd,
                first24=calls[:24].sum(0),rank_only=(a[:,:2]<=5).sum(0),
                sampled=summary(calls[:,0]),analytic=summary(calls[:,1]),check=checked,rows=a)


if __name__=="__main__":
    t=time.perf_counter()
    x,m=recover()
    op,end=m[:2]
    blocks=blocks_for(x,op,end)
    sd=np.sqrt(sum(row[-1].var() for row in blocks))
    rows=[]
    for j,s in enumerate([0,.5,1,2,4]):
        row=run(x,op,end,blocks,sd,j,s)
        rows.append(row)
        print({k:v for k,v in row.items() if k!='rows'},flush=True)
    dump("tilt",dict(sd=sd,results=rows))
    print(time.perf_counter()-t)
