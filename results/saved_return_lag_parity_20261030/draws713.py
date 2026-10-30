"""Stratified whole-block bootstrap; per-draw serialized sufficient statistics."""
import collections, math
import numpy as np
from study713 import ROLES, SEED, groupD

def run(rows,ndraw=2000):
 ids=sorted({r['trial'] for r in rows}); n=len(ids); by={(r['trial'],r['id']):r for r in rows}; strata=collections.defaultdict(list)
 for i,t in enumerate(ids):
  r=by[t,'K0'];strata[(r['language'],r['book'])].append(i)
 rng=np.random.default_rng(SEED);weights=np.zeros((ndraw,n),dtype=np.float64)
 for _,ix in sorted(strata.items()):
  samples=rng.choice(ix,(ndraw,len(ix)),replace=True)
  for j in range(ndraw):np.add.at(weights[j],samples[j],1)
 data={}
 for lang in ('all','en','fi'):
  for role in ROLES:
   for subset in ('all','own_corner','joint_corner'):
    x=np.zeros((n,258),dtype=np.float64); gd=np.zeros((n,2),dtype=np.float64)
    for i,t in enumerate(ids):
     r=by[t,role];valid=(lang=='all' or r['language']==lang) and (subset=='all' or (r['corner'] if subset=='own_corner' else by[t,'K0']['corner'] and by[t,'R_6_3']['corner']))
     if valid:
      x[i,:256]=np.asarray(r['arrays']).reshape(-1); x[i,256]=1; d=groupD(r)
      if d is not None:gd[i]=[d,1]
    # Rounded integers are exact because every sum is below 2**53.
    sums=weights@x; gm=weights@gd
    data[f'{lang}/{role}/{subset}']={'counts':sums[:,:256].astype(np.int64).tolist(),'groups':sums[:,256].astype(np.int64).tolist(),'group_D_sum':gm[:,0].tolist(),'group_D_n':gm[:,1].astype(np.int64).tolist()}
 k=np.array([groupD(by[t,'K0']) if groupD(by[t,'K0']) is not None else np.nan for t in ids]);r=np.array([groupD(by[t,'R_6_3']) if groupD(by[t,'R_6_3']) is not None else np.nan for t in ids]);v=r-k; mask=np.isfinite(v);den=weights@mask.astype(float);num=weights@np.nan_to_num(v);draw=[float(a/b) if b else None for a,b in zip(num,den)];good=sorted(a for a in draw if a is not None)
 return {'seed':SEED,'draw_count':ndraw,'primary':float(np.mean(v[mask])) if mask.any() else None,'primary_draws':draw,'primary_undefined':ndraw-len(good),'primary_interval':[good[math.ceil(.025*len(good))-1],good[math.ceil(.975*len(good))-1]] if good else None,'cells':data,'strata':{str(k):len(v) for k,v in sorted(strata.items())}}
