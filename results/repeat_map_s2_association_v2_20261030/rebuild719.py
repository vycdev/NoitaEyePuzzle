"""Separate implementation of rank/rate statistics and resampling for control audits."""
from collections import defaultdict
import math
import numpy as np
from scipy.stats import rankdata

def independent_metrics(rs):
 x=np.fromiter((r['J'] for r in rs),float); y=np.fromiter((r['S2'] for r in rs),float)
 if len(x)>1:
  rx=rankdata(x); ry=rankdata(y);rx-=rx.mean();ry-=ry.mean();den=float(np.sqrt(np.sum(rx*rx)*np.sum(ry*ry)));cor=float(np.sum(rx*ry)/den) if den else None
 else:cor=None
 out={'rho':cor}
 for name,mask in [('low',x<111),('high',x>=111)]:
  n=int(np.count_nonzero(mask));g=np.fromiter((r['G'] for r in rs),bool);ng=int(np.count_nonzero(mask&g))
  for k,field in [('corner','C'),('band','band')]:
   v=np.fromiter((r[field] for r in rs),bool)
   out[name+'_'+k+'_rate']=float(np.count_nonzero(mask&v)/n) if n else None
   out[name+'_within_G_'+k+'_rate']=float(np.count_nonzero(mask&g&v)/ng) if ng else None
 for k in ('corner','band'):
  a=out['high_'+k+'_rate'];b=out['low_'+k+'_rate'];out[k+'_high_minus_low']=None if a is None or b is None else a-b
 return out

def independent_bootstrap(p,q,reps=2000,seed=71920261030):
 strata=defaultdict(list)
 for t in p:
  r=p[t];strata[(r['language'],r['book'],t in q)].append(t)
 gen=np.random.default_rng(seed);all_values=defaultdict(list)
 for _ in range(reps):
  chosen=[]
  for k in sorted(strata):
   pool=sorted(strata[k]);chosen.extend(pool[int(i)] for i in gen.integers(0,len(pool),size=len(pool)))
  common=[x for x in chosen if x in q]
  for scope in ('all','en','fi'):
   selected=[t for t in chosen if scope=='all' or p[t]['language']==scope];paired=[t for t in common if scope=='all' or p[t]['language']==scope]
   a=independent_metrics([p[t] for t in selected]);b=independent_metrics([p[t] for t in paired]);c=independent_metrics([q[t] for t in paired])
   for label,d in [('K0_full',a),('K0_common_R_8_0',b),('R_8_0_full',c)]:
    for k,v in d.items():all_values[(label,scope,k)].append(v)
   for k in c:all_values[('paired_R80_minus_K0',scope,k)].append(None if b[k] is None or c[k] is None else c[k]-b[k])
 result={}
 for keys,vs in all_values.items():
  good=sorted(v for v in vs if v is not None);ends=[good[max(0,math.ceil(z*len(good))-1)] if good else None for z in (.025,.975)]
  result['/'.join(keys)]={'interval':ends,'undefined':len(vs)-len(good),'draws':len(vs)}
 return result

def normalize(x):
 if isinstance(x,float):return round(x,12)
 if isinstance(x,dict):return {k:normalize(v) for k,v in x.items()}
 if isinstance(x,list):return [normalize(v) for v in x]
 return x
