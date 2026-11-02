from common886 import *
from pipeline886 import *
import numpy as np
EYE=read(ROOT/'results/marathon51_20261102/EYE_COMPARATOR.json')['values']
SCALARS=['S2','E8','Omega','R','J','M','largest','passages','closures','closures_m','noncommuting','triangle','triangle_fail','guards','selected_guards']
def load(stage):
 out=[]
 for slot in [0,1]:
  p=G/stage/f'part{slot}/rows.jsonl'
  if p.exists():out.extend(lines(p))
 return sorted(out,key=lambda r:(r['index'],r['id']))
def compact(rows):
 out={}
 for a in sorted({r['id']for r in rows}):
  for lang in ['all','en','fi']:
   v=[r for r in rows if r['id']==a and(lang=='all'or r['language']==lang)]
   if not v:continue
   omega=np.array([r['Omega']for r in v]);out[a+'/'+lang]=dict(n=len(v),events={e:sum(bool(r[e])for r in v)for e in EVENTS},first_fail=dict(collections.Counter(r['first_fail']for r in v)),means={s:float(np.mean([r[s]for r in v if s in r]))if any(s in r for r in v)else None for s in SCALARS},medians={s:float(np.median([r[s]for r in v if s in r]))if any(s in r for r in v)else None for s in SCALARS},bins_mean=np.mean([r['bins']for r in v],axis=0).tolist(),bins_median=np.median([r['bins']for r in v],axis=0).tolist(),gaps_mean=np.mean([r['gaps']for r in v],axis=0).tolist(),Omega_placement=float((np.sum(omega<EYE['Omega'])+.5*np.sum(omega==EYE['Omega']))/len(v)),closure_distribution=dict(collections.Counter(r['closures']for r in v)),merged_closure_distribution=dict(collections.Counter(r['closures_m']for r in v)))
 return out
def comparisons(g,old):
 out={}
 for c in CELLS:
  for t in TEXTS:
   a=c+'_'+t
   if a not in g:continue
   out[a]={}
   for e in ['LATE5','CMm5','JOINT51']:
    x=g[a];out[a][e]={}
    for name in ['REF_'+t,a+'_NULL']:
     if name in g:
      y=g[name];out[a][e][name]=dict(k=x[e],n=x['n'],j=y[e],m=y['n'],p_greater=fisher(x[e],x['n'],y[e],y['n']),p_two_sided=fisher(x[e],x['n'],y[e],y['n'],'two-sided'))
    if a in old and e in ['LATE5','JOINT51']:
     y=old[a];out[a][e]['882']=dict(k=x[e],n=x['n'],j=y[e],m=y['n'],p_two_sided=fisher(x[e],x['n'],y[e],y['n'],'two-sided'))
 return out
