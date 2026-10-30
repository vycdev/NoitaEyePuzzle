"""Stratified whole-block bootstrap; every role uses the same block draws."""
import numpy as np
from collections import defaultdict
FLOORS=('passages','extras','closures','noncommuting','triangle_agreements')
EVENTS=('joint','corner','Q','E','run13','full_run13')

def bootstrap(rows,alloc,arms,reps=2000,seed=731731):
 ids=sorted(alloc);strata=defaultdict(list)
 for i,t in enumerate(ids):strata[(alloc[t]['language'],alloc[t]['book'])].append(i)
 rng=np.random.default_rng(seed);draws=np.concatenate([rng.choice(v,(reps,len(v)),replace=True) for v in strata.values()],axis=1)
 by={(r['trial'],r['id']):r for r in rows};out={}
 def vector(arm,fn):return np.array([fn(by[t,arm]) if (t,arm) in by else np.nan for t in ids],float)
 def interval(x):
  return [float(q) for q in np.quantile(x,[.025,.975])] if not np.isnan(x).any() else [None,None]
 for arm in arms+[a+'_NULL' for a in arms]:
  val={f:vector(arm,lambda r,f=f:r[f]) for f in ('S2','R','J','M')}
  val.update({f:vector(arm,lambda r,f=f:np.nan if r.get('cap') and f in ('joint','corner','E') else int(r[f])) for f in EVENTS})
  val.update({'floor_'+f:vector(arm,lambda r,f=f:np.nan if r.get('cap') and f=='closures' else int(r['hits'][f])) for f in FLOORS})
  val.update({f'occ_{i}':vector(arm,lambda r,i=i:r['occupancy'][i]) for i in range(5)})
  base=vector('K0_NULL' if arm.endswith('_NULL') else 'K0',lambda r:r['J'])
  nullJ=vector(arm+'_NULL',lambda r:r['J']) if not arm.endswith('_NULL') else None
  nullrun=vector(arm+'_NULL',lambda r:int(r['run13'])) if not arm.endswith('_NULL') else None
  for scope in ('all','en','fi'):
   sel=np.ones(len(ids),bool) if scope=='all' else np.array([alloc[t]['language']==scope for t in ids]);d=draws[:,sel[draws[0]]]
   expected=[t for t in ids if (scope=='all' or alloc[t]['language']==scope) and (not arm.endswith('_NULL') or alloc[t]['null'])]
   incomplete=any((t,arm) not in by for t in expected);capped=any(by[t,arm].get('cap',False) for t in expected if (t,arm) in by)
   with np.errstate(invalid='ignore'):
    result={}
    for f,v in val.items():
     arr=v[d];good=~np.isnan(arr);den=good.sum(axis=1);valid=den>0
     if not valid.all():result[f]=[None,None];continue
     if f in ('S2','R','J','M'):
      import warnings
      with warnings.catch_warnings():warnings.simplefilter('ignore',RuntimeWarning);q=np.nanmedian(arr,axis=1)
     else:q=np.nansum(arr,axis=1)/den
     result[f]=interval(q)
    def paired(x,y,median):
     a=(x-y)[d];valid=(~np.isnan(a)).sum(axis=1)>0
     if not valid.all():return [None,None]
     import warnings
     with warnings.catch_warnings():
      warnings.simplefilter('ignore',RuntimeWarning)
      v=np.nanmedian(a,axis=1) if median else np.nanmean(a,axis=1)
     return interval(v)
    result['paired_delta_J']=paired(val['J'],base,True)
    if nullJ is not None:result['J_vs_own_null']=paired(val['J'],nullJ,True);result['run_vs_own_null']=paired(val['run13'],nullrun,False)
    if not arm.endswith('_NULL') and any((t,arm+'_NULL') not in by for t in expected if alloc[t]['null']):result['J_vs_own_null']=[None,None];result['run_vs_own_null']=[None,None]
    if incomplete:result={k:[None,None] for k in result}
    elif capped:
     for k in ('joint','corner','E','floor_closures'):result[k]=[None,None]
    out.setdefault(scope,{})[arm]=result
 return {'seed':seed,'resamples':reps,'method':'language/book-stratified whole blocks; same sampled IDs across all arms and null roles; equal-weight block occupancies','intervals':out}
