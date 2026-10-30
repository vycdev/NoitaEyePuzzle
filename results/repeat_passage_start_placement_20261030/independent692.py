#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent report consumer: own ordering, ranks, bootstrap and Markdown."""
import collections,math
from fractions import Fraction
import numpy as np
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3'); NAMES=('mean','variance','relative_mean','relative_variance')
def reconstruct(rows,target,reps=2000,seed=69220261030):
 provenance={}; roles=set()
 for row in rows:
  role=(row['id'],row['trial'])
  if role in roles or role[0] not in ARMS:raise ValueError('bad role')
  roles.add(role); old=provenance.setdefault(role[1],(row['language'],row['book']))
  if old!=(row['language'],row['book']):raise ValueError('bad block')
 trials=sorted(provenance); by_index={t:i for i,t in enumerate(trials)}; strata=collections.defaultdict(list)
 for t,info in provenance.items():strata[info].append(by_index[t])
 cells={}
 for lang in ('all','en','fi'):
  for arm in ARMS:
   for scope in ('overall','corner'):
    key='/'.join((lang,arm,scope)); group=[r for r in rows if r['id']==arm and (lang=='all' or lang==r['language']) and (scope=='overall' or r['corner'])]; metrics=[]
    for k,name in enumerate(NAMES):
     ordered=sorted((Fraction(*r['values'][k]),by_index[r['trial']]) for r in group if r['values'] is not None)
     vals=[v for v,_ in ordered]; index=np.array([i for _,i in ordered],dtype=np.int32);n=len(vals)
     less=sum(v<target[k] for v in vals); ties=sum(v==target[k] for v in vals)
     lo=vals[math.ceil(n*.025)-1] if n else None;hi=vals[math.ceil(n*.975)-1] if n else None
     rec={'metric':name,'n':n,'missing':len(group)-n,'strict_below':less,'equal':ties,'strict_above':n-less-ties,'midrank':(less+ties/2)/n if n else None,'resolution':1/n if n else None,'band':[str(lo),str(hi)] if n else None,'quantiles':{str(p):str(vals[max(0,math.ceil(p*n)-1)]) for p in (0,.025,.25,.5,.75,.975,1)} if n else None,'target_inside':lo<=target[k]<=hi if n else None}
     metrics.append([rec,vals,index,less,ties,[]])
    cells[key]=(group,metrics)
 rng=np.random.default_rng(seed)
 for _ in range(reps):
  counts=np.zeros(len(trials),dtype=np.int32)
  for key in sorted(strata):
   pop=np.asarray(sorted(strata[key]),dtype=np.int32); sample=rng.choice(pop,len(pop),replace=True);counts+=np.bincount(sample,minlength=len(trials)).astype(np.int32)
  for group,metrics in cells.values():
   for rec,vals,ix,less,ties,samples in metrics:
    mass=counts[ix];n=int(np.sum(mass))
    if not n:samples.append(None);continue
    cum=mass.cumsum();left=int(np.searchsorted(cum,math.ceil(n*.025)));right=int(np.searchsorted(cum,math.ceil(n*.975)))
    samples.append((n,(int(np.sum(mass[:less]))+int(np.sum(mass[less:less+ties]))/2)/n,float(vals[left]),float(vals[right])))
 groups={}
 for key,(group,metrics) in cells.items():
  out=[]
  for rec,vals,ix,less,ties,samples in metrics:
   finite=[v for v in samples if v is not None]
   def limits(k):
    a=sorted(x[k] for x in finite)
    return [a[math.ceil(.025*len(a))-1],a[math.ceil(.975*len(a))-1]] if a else None
   rec['bootstrap']={'replicates':reps,'undefined':reps-len(finite),'sparse_denominator_le_10':sum(s[0]<=10 for s in finite),'denominator_95':limits(0),'rank_95':limits(1),'lower_band_endpoint_95':limits(2),'upper_band_endpoint_95':limits(3)};out.append(rec)
  groups[key]={'rows':len(group),'statistics':out}
 return {'seed':seed,'replicates':reps,'trial_count':len(trials),'strata':{str(k):len(v) for k,v in strata.items()},'groups':groups}
def render(x):
 lines=['|Group|Metric|n|Missing|Below|Equal|Above|Mid-rank|95% band|','|---|---|---:|---:|---:|---:|---:|---:|---|']
 for key, group in x['groups'].items():
  for r in group['statistics']:
   vals=(key,r['metric'],r['n'],r['missing'],r['strict_below'],r['equal'],r['strict_above'],r['midrank'],r['band']); lines.append('|'+'|'.join(str(v) for v in vals)+'|')
 return '\n'.join(lines)+'\n'
