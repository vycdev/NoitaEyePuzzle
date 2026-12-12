"""Simulate decision variability conditional on the same nine panels."""
import json
import time
import numpy as np
from scipy.stats import binom,binomtest
from main import plan,rng_for,shuffle_masks,dump,OUT
from exact import recover,values


def simulate(x,mask,rng,check,draws=499):
    pool=np.tile((x*mask).sum(axis=0).astype(np.int16),(draws,1))
    if check:
        replay=np.tile(x,(draws,1,1))
    for i in range(len(x)):
        f=np.flatnonzero(~mask[i])
        shuffled=rng.permuted(np.tile(x[i,f].astype(np.int16),(draws,1)),axis=1)
        pool[:,f]+=shuffled
        if check:
            replay[:,i,f]=shuffled
    if check:
        assert (pool>0).all() and np.array_equal(replay.sum(axis=1),pool)
    sq=np.einsum("ij,ij->i",pool,pool,dtype=np.int64)
    return sq*83/1027-1027


def main():
    t=time.perf_counter()
    x,m=recover()
    op,atlas=m[:2]
    obs=(x.sum(0)**2).sum()*83/1027-1027
    strata=plan(x,op,atlas)
    start=values(x,op[None])
    rows=[]
    for case in range(128):
        rng=rng_for("crossed",case)
        masks=np.concatenate(([op,atlas],shuffle_masks(rng,op,strata,399)))
        truth=np.vstack((start,values(x,masks[1:])))
        a=np.array([simulate(x,mask,rng,j<3) for j,mask in enumerate(masks)])
        deviations=(a-truth[:,0,None])/truth[:,1,None]
        assert a.std(axis=1).min()>0
        z=(obs-a.mean(axis=1))/a.std(axis=1,ddof=1)
        hits=[int((u[2:]<=threshold+1e-12).sum()) for u,threshold in
              [(truth[:,2],truth[1,2]),(z,truth[1,2]),(z,z[1])]]
        assert min(truth[0,2],z[0])>max(truth[1,2],z[1])
        rows.append(hits+[z[0],z[1],deviations.mean(),(deviations**2).mean()])
    a=np.array(rows)
    check=(a[:,-2:].mean(0)-[0,1])*np.sqrt(len(a))/a[:,-2:].std(axis=0,ddof=1)
    assert max(abs(check))<6
    p=(a[:,:3]+1)/400
    calls=p<=.05
    ci=[list(binomtest(int(c),128).proportion_ci(.99)) for c in calls.sum(0)]
    prec=json.loads((OUT/'exact.json').read_text())['precision']
    prob=binom.cdf(19,399,[prec['hits']/prec['n'],*prec['ci99']])
    summary=dict(se=check,calls=calls.sum(0),ci99=ci,predicted=prob,
                 changes=(calls[:,:2]!=calls[:,1:]).sum(0),net_changes=(calls[:,0]!=calls[:,2]).sum(),
                 mean=p.mean(0),sd=p.std(0,ddof=1),cor=np.corrcoef(p.T),
                 sd_delta=(p[:,[1,2,2]]-p[:,[0,1,0]]).std(0,ddof=1))
    dump("crossed",dict(summary=summary,rows=rows))
    print(summary,time.perf_counter()-t)


if __name__=="__main__":
    main()
