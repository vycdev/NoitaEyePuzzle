import json,sys,math
from pathlib import Path
import numpy as np
from scipy.stats import beta
import finalize,instrument
P=Path(__file__).resolve().parent
G=P.parent/'generated'/'continuation'

def ci(k,n,alpha=.025):
    return [0. if k==0 else float(beta.ppf(alpha/2,k,n-k+1)),1. if k==n else float(beta.ppf(1-alpha/2,k+1,n-k))]
rows=finalize.load(G/'fresh_main.jsonl');out=finalize.build(rows,2000)
by={(q['lang'],q['cell'],q['reader']):q for q in out['cells']}; intervals=[]
for cell in ['k0','k1','k2','k3','k4','fixed2','free_text']:
 for reader in ['K0','LF3','LF4']:
  a,b=[by[(l,cell,reader)] for l in (0,1)]
  for event in ['mask','any13','return13']:
   bounds=[ci(q[event],q['n']) for q in (a,b)]
   intervals.append({'cell':cell,'reader':reader,'event':event,'counts':[a[event],b[event]],'n':[a['n'],b['n']],'balanced_rate':(a[event]+b[event])/2000,'language_97_5_intervals':bounds,'balanced_95_conservative':[(bounds[0][i]+bounds[1][i])/2 for i in (0,1)]})
# Per-replicate burst counts preserve all within-replicate dependencies.
sp=np.zeros((2000,3,25),dtype=np.int16); reads={'K0':0,'LF3':1,'LF4':2}
for row in rows:
 if row['cell'] not in ['k1','k2','k3','k4']:continue
 for l in instrument.independent(row['bits'])['bursts']:sp[row['rep'],reads[row['reader']],min(l,25)-1]+=1
rng=np.random.default_rng(339100000);boot=np.empty((500,3,25))
for j in range(500):
 idx=np.concatenate((rng.choice(np.arange(0,2000,2),1000),rng.choice(np.arange(1,2000,2),1000)))
 boot[j]=sp[idx].mean(axis=0)
result={'events':intervals,'spectra':{r:{'counts':sp[:,i,:].sum(axis=0).tolist(),'mean_per_replicate':sp[:,i,:].mean(axis=0).tolist(),'bootstrap95':np.quantile(boot[:,i,:],[.025,.975],axis=0).tolist()} for r,i in reads.items()},'bootstrap':'500 language-stratified whole-replicate draws; percentile intervals pointwise, no simultaneous coverage','bins':'1..24, >=25'}
(P/'INTERVALS.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
