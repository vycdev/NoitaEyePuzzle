#!/Users/vycdev/eyeloop/venv/bin/python
"""Whole-source-block stratified resampling, paired roles carried together."""
import numpy as np
from report714 import ROLES,validate

def bootstrap(rows,target,draws=2000,seed=71420261030):
 groups=validate(rows);rng=np.random.default_rng(seed);result={}
 for cohort,roles in ROLES.items():
  blockids=sorted(b for c,b in groups if c==cohort); strata={}
  for b in blockids:
   row=groups[cohort,b][roles[0]];strata.setdefault((row['language'],row['book']),[]).append(b)
  collected={f'{cohort}/{role}/{language}/{scope}':[] for role in roles for language in ('all','en','fi') for scope in ('all','corner')}
  for _ in range(draws):
   sample=[]
   for pool in strata.values():sample.extend(np.asarray(pool)[rng.integers(0,len(pool),len(pool))].tolist())
   for role in roles:
    subset=[groups[cohort,b][role] for b in sample]
    for language in ('all','en','fi'):
     for scope in ('all','corner'):
      selected=[r for r in subset if (language=='all' or r['language']==language) and (scope=='all' or r['corner'])];n=len(selected); vals=[]
      for stat in ('D','C'):
       x=np.sort(np.fromiter((r[stat] for r in selected),dtype=np.int64,count=n));
       if n:
        lo=int(np.searchsorted(x,target[stat],side='left'));hi=int(np.searchsorted(x,target[stat],side='right'));vals.append([int(x[max(0,int(np.ceil(n*.025))-1)]),int(x[max(0,int(np.ceil(n*.975))-1)]),(lo+hi)/(2*n)])
       else:vals.append([None,None,None])
      collected[f'{cohort}/{role}/{language}/{scope}'].append([n,*vals])
  result.update(collected)
 return result
