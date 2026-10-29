"""Reproduce the frozen integer-rounding planning draws; descriptive variation only."""
from common import *
import numpy as np

def do():
 root=Path('/Users/vycdev/code/NoitaEyePuzzle/results');specs={'BC4':('joint_corner_encoder_20261029','DP2-S0','TB3-S0'),'LR4':('marathon16_20261029','DP2','TB3')};data={}
 for arm,(folder,ca,ref) in specs.items():
  r=rows(root/folder/'generated/pilot_scores.jsonl');b={(x['id'],x['trial']):x for x in r if not x['control']};tt=sorted(t for a,t in b if a==ca);assert len(tt)==32
  data[arm]=np.array([[b[ref,t]['S2'],b[ref,t]['E8'],b[ca,t]['S2'],b[ca,t]['E8'],sum(b[ca,t]['bin_opportunities'][:2]),sum(b[ca,t]['bin_opportunities'][2:4]),int(b[ref,t]['language']=='fi')] for t in tt],float)
 result={}
 for n in [32,64]:
  rng=np.random.default_rng(238900001+n);ix={}
  for arm in ['BC4','LR4']:
   a=data[arm];en=np.where(a[:,6]==0)[0];fi=np.where(a[:,6]==1)[0];assert len(en)==len(fi)==16
   ix[arm]=np.column_stack([rng.choice(en,(4096,n//2)),rng.choice(fi,(4096,n//2))]).reshape(4096,2,n//2).transpose(0,2,1).reshape(4096,n)
  for arm in ['BC4','SG4_skip','LR4']:
   if arm=='SG4_skip':rng.random((4096,n));rng.random((4096,n));continue
   base=data[arm];a=base[ix[arm]];sadd=15-float((base[:,2]-base[:,0]).mean());eadd=float((base[:,1]-base[:,3]).mean())-.1
   ns=a[:,:,2]+np.floor(sadd)+(rng.random((4096,n))<sadd%1);te=(a[:,:,3]+eadd)*ns;ne=np.floor(te)+(rng.random((4096,n))<te%1)
   assert np.all(ns>0) and np.all(ne>=0) and np.all(ne<=ns) and np.all(ne<=a[:,:,4]) and np.all(ns-ne<=a[:,:,5])
   de=a[:,:,1]-ne/ns;ds=ns-a[:,:,0];out={}
   for lang,sl in [('all',slice(None)),('en',slice(0,None,2)),('fi',slice(1,None,2))]:
    x=de[:,sl];y=ds[:,sl];out[lang]={'replicates':4096,'n_per_replicate':x.shape[1],'mean_sample_E8_variance':float(np.var(x,axis=1,ddof=1).mean()),'mean_sample_S2_variance':float(np.var(y,axis=1,ddof=1).mean()),'mean_sample_covariance':float(np.mean(np.sum((x-x.mean(axis=1,keepdims=True))*(y-y.mean(axis=1,keepdims=True)),axis=1)/(x.shape[1]-1)))}
   result[arm+':n'+str(n)]=out
 return dict(scope='Mean within-replicate sample variance/covariance in frozen 238 balanced, centered, integer-rounded score-level planning distribution; seed 238900001+n, 4096 replications; original controls only. Not physical candidate variance.',data=result)
if __name__=='__main__':clock('planning variance before');save('PLANNING_VARIANCE.json',do());clock('planning variance checkpoint')
