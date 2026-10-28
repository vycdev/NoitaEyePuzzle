"""Rank/folded split R-hat and autocorrelation ESS for the independent null."""
import json
import math
import numpy as np
from scipy.stats import rankdata, norm
from selection_matched_families_20261028 import OUT, GEN, read, put, clock, pin

def split(x):
    n=x.shape[1]//2
    return np.concatenate([x[:,:n],x[:,-n:]],axis=0)

def rank_normal(x):
    return norm.ppf((rankdata(x,method='average').reshape(x.shape)-.375)/(x.size+.25))

def rhat(x):
    if np.ptp(x)==0:
        return 1.
    m,n=x.shape
    w=np.var(x,axis=1,ddof=1).mean()
    b=n*np.var(x.mean(axis=1),ddof=1)
    return float(np.sqrt(((n-1)/n*w+b/n)/w)) if w else math.inf

def ess(x):
    if np.ptp(x)==0:
        return float(x.size)
    m,n=x.shape
    w=np.var(x,axis=1,ddof=1).mean()
    vp=(n-1)/n*w+np.var(x.mean(axis=1),ddof=1)
    if vp<=0:
        return 0.
    centered=x-x.mean(axis=1,keepdims=True)
    fft=np.fft.rfft(centered,n=2*n,axis=1)
    ac=np.fft.irfft(fft*np.conjugate(fft),n=2*n,axis=1)[:,:n]/n
    rho=1-(w-ac.mean(axis=0))/vp
    rho[0]=1.
    pairs=[]
    for i in range(0,n-1,2):
        p=rho[i]+rho[i+1]
        if p<0:
            break
        pairs.append(min(p,pairs[-1]) if pairs else p)
    tau=max(1.,-1+2*sum(pairs))
    return float(min(x.size,x.size/tau))

def diagnostic(x):
    s=split(x);z=rank_normal(s);f=rank_normal(np.abs(s-np.median(s)))
    rr=max(rhat(z),rhat(f))
    bulk=ess(z);tails=min(ess((s<=np.quantile(s,.05)).astype(float)),ess((s>=np.quantile(s,.95)).astype(float)))
    return dict(rank_split_rhat=rhat(z),folded_split_rhat=rhat(f),Rhat=rr,bulk_ESS=bulk,tail_ESS=tails,
                pass_rule=bool(rr<1.05 and bulk>=400 and tails>=400),chain_means=x.mean(axis=1).tolist(),
                chain_ranges=[[int(a.min()),int(a.max())] for a in x])

def run():
    clock('stage1 before frozen diagnostics')
    completion=read(OUT/'NULL_COMPLETION.json')
    rows=[json.loads(x) for x in (GEN/'NULL_CHAINS.jsonl').read_text().splitlines()]
    assert len(rows)==16384 and [(x['chain'],x['draw']) for x in rows]==[(a,b) for a in range(8) for b in range(2048)]
    metrics={k:np.array([r[k] for r in rows]).reshape(8,2048) for k in ['changed','extra','extra5','max_offsets','total','attempts']}
    ds={k:diagnostic(metrics[k]) for k in ['changed','extra']}
    passed=all(d['pass_rule'] for d in ds.values()) and completion['seconds']<4500
    summary={}
    for k,a in metrics.items():
        v,c=np.unique(a,return_counts=True)
        summary[k]=dict(n=a.size,min=int(a.min()),mean=float(a.mean()),median=float(np.median(a)),
                        q025=float(np.quantile(a,.025)),q975=float(np.quantile(a,.975)),max=int(a.max()),histogram={str(x):int(y) for x,y in zip(v,c)})
    ps=[]
    for endpoint,observed in [('extra',13),('extra5',3),('max_offsets',4)]:
        events=metrics[endpoint]>=observed;num=1+int(events.sum());raw=num/16385
        neff=ess(split(events.astype(float)))
        ps.append(dict(endpoint=endpoint,observed=observed,exceedances=int(events.sum()),numerator=num,denominator=16385,
                       raw_p=raw,corrected_p=min(1,3*raw),event_ESS=neff,
                       MCSE=math.sqrt(float(events.mean())*(1-float(events.mean()))/max(1,neff)),
                       certification='EMPIRICAL_DIAGNOSTICS_PASS' if passed else 'UNCERTIFIED'))
    stamp=clock('stage1 diagnostics checkpoint')
    put(OUT/'STAGE1_DIAGNOSTICS.json',dict(pass_rule=passed,diagnostics=ds,chain_count=8,burn_in=65536,thinning=256,N=16384,
         qualification='Passing the frozen empirical R-hat/ESS thresholds is not a mathematical finite-time stationarity guarantee. Uniform-P stationary target and irreducibility are proved separately; final packets are P-conditional, not uniformly sampled across all feasible packets.',
         duration_sampling_s=completion['seconds'],clock=stamp))
    put(OUT/'NULL_SUMMARY.json',dict(N=16384,certification='PASS' if passed else 'UNCERTIFIED',endpoints=ps,summary=summary,
        distribution=pin('results/selection_matched_families_20261028/generated/NULL_CHAINS.jsonl')))
    print(json.dumps(dict(diagnostics=ds,pass_rule=passed,endpoints=ps)))

if __name__=='__main__':
    run()
