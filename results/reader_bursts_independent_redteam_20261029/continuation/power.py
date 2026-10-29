#!/usr/bin/env python3
"""Language-stratified bootstrap, conditional paired-sign Monte Carlo test."""
import json,math,time
from pathlib import Path
import numpy as np
from scipy.stats import beta
P=Path(__file__).resolve().parent
z=json.loads((P/'PILOT_TABLE.json').read_text());d=np.array([v for _,v in z['paired']],dtype=np.int16);rng=np.random.default_rng(339010128)
NBOOT=1000;NPERM=1999;passed=0;ties=0;nullties=0;grid={};start=time.monotonic()
for _ in range(NBOOT):
    sample=np.concatenate([rng.choice(d[::2],1000),rng.choice(d[1::2],1000)])
    obs=int(sample.sum());ties+=int(obs==0)
    values,counts=np.unique(np.abs(sample),return_counts=True);null=np.zeros(NPERM,dtype=np.int32)
    for v,n in zip(values,counts):
        if v: null+=int(v)*(2*rng.binomial(int(n),.5,size=NPERM)-int(n))
    nullties+=int(np.count_nonzero(np.abs(null)==abs(obs)))
    extreme=int(np.count_nonzero(np.abs(null)>=abs(obs))); rank=1+extreme;p=rank/(NPERM+1);grid[str(rank)]=grid.get(str(rank),0)+1;passed+=p<=.01
cells=z['cells'];k0=[q for q in cells if q['cell']=='k0'];control=all(q['any13']==q['n'] and q['return13']==q['mask']==0 and not q['spectrum'] for q in k0)
lo=0 if passed==0 else float(beta.ppf(.025,passed,NBOOT-passed+1));hi=1 if passed==NBOOT else float(beta.ppf(.975,passed+1,NBOOT-passed))
out={'bootstrap':NBOOT,'n_main':2000,'sign_draws':NPERM,'resolution':1/(NPERM+1),'alpha':.01,'test':'two-sided paired sign randomization; plus-one Monte Carlo p, >= includes ties, whole replicate shared across cells; exact conditional exchangeability required','power':passed/NBOOT,'power_95_monte_carlo_interval':[lo,hi],'passing_draws':passed,'bootstrap_ties':ties,'null_ties':nullties,'pilot_zero_differences':int((d==0).sum()),'pilot_mean':float(d.mean()),'language_means':[float(d[::2].mean()),float(d[1::2].mean())],'p_rank_counts':grid,'k0_exact':control,'seconds':round(time.monotonic()-start,3)}
(P/'POWER.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
