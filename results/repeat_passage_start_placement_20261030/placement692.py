#!/Users/vycdev/eyeloop/venv/bin/python
"""Serialized group statistics and finite-book block bootstrap for step 692."""
import collections, json, math, pathlib
from fractions import Fraction
import numpy as np
from endpoints692 import stream,literal,as_json,corner
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3')
METRICS=('mean','variance','relative_mean','relative_variance')
def reduce_packet(p,r):
 if (p['id'],p['trial'],p['language'],p['book']) != (r['id'],r['trial'],r['language'],r['book']): raise ValueError('identity or provenance mismatch')
 a=stream(p['H']); b=literal(p['H'])
 if a!=b:raise ValueError('endpoint routes disagree')
 c=corner(r)
 if c != r['group_corner']:raise ValueError('stored corner mismatch')
 return dict(id=p['id'],trial=p['trial'],language=p['language'],book=p['book']['id'],corner=c,values=as_json(a),passages=len(p['H']))
def read_rows(path):
 with open(path) as f:return [json.loads(s) for s in f]
def consume(rows,target,replicates=2000,seed=69220261030):
 """Whole trial resampling stratified by language/book; paired memberships retained."""
 seen=set(); trial_meta={}
 for r in rows:
  ident=(r['id'],r['trial'])
  if ident in seen or r['id'] not in ARMS:raise ValueError('duplicate/unknown identity')
  seen.add(ident); m=(r['language'],r['book']); t=r['trial']
  if t in trial_meta and trial_meta[t]!=m:raise ValueError('trial provenance mismatch')
  trial_meta[t]=m
 tids=sorted(trial_meta); index={t:i for i,t in enumerate(tids)}; strata=collections.defaultdict(list)
 for t,m in trial_meta.items():strata[m].append(index[t])
 groups={}
 for language in ('all','en','fi'):
  for arm in ARMS:
   for corner_only in (False,True):
    key=f'{language}/{arm}/{"corner" if corner_only else "overall"}'
    rs=[r for r in rows if r['id']==arm and (language=='all' or r['language']==language) and (not corner_only or r['corner'])]
    groups[key]=(rs,[])
    for k,targ in enumerate(target):
     valid=[(Fraction(*r['values'][k]),index[r['trial']]) for r in rs if r['values'] is not None]
     valid.sort(key=lambda z:z[0]); n=len(valid); values=[x[0] for x in valid]; idx=np.array([x[1] for x in valid],dtype=np.int32)
     below=sum(x<targ for x in values);equal=sum(x==targ for x in values)
     def quant(p):return values[max(0,math.ceil(p*n)-1)] if n else None
     qlo,qhi=quant(.025),quant(.975)
     groups[key][1].append(dict(metric=METRICS[k],n=n,missing=len(rs)-n,strict_below=below,equal=equal,strict_above=n-below-equal,midrank=(below+equal/2)/n if n else None,resolution=1/n if n else None,band=[str(qlo),str(qhi)] if n else None,quantiles={str(p):str(quant(p)) for p in (0,.025,.25,.5,.75,.975,1)} if n else None,target_inside=(qlo<=targ<=qhi) if n else None,_values=values,_idx=idx,_split=(below,equal),_bootstrap=[]))
 rng=np.random.default_rng(seed)
 for _ in range(replicates):
  weight=np.zeros(len(tids),dtype=np.int32)
  for key in sorted(strata):
   indices=sorted(strata[key])
   indices=np.array(indices,dtype=np.int32); draws=rng.choice(indices,len(indices),replace=True);weight+=np.bincount(draws,minlength=len(tids)).astype(np.int32)
  for rs,metrics in groups.values():
   for z in metrics:
    w=weight[z['_idx']]; n=int(w.sum()); below,equal=z['_split']
    if not n:z['_bootstrap'].append(None);continue
    c=np.cumsum(w); lo=int(np.searchsorted(c,math.ceil(.025*n),side='left')); hi=int(np.searchsorted(c,math.ceil(.975*n),side='left'))
    z['_bootstrap'].append((n,(int(w[:below].sum())+int(w[below:below+equal].sum())/2)/n,float(z['_values'][lo]),float(z['_values'][hi])))
 out={}
 for key,(rs,metrics) in groups.items():
  data=[]
  for z in metrics:
   boot=[x for x in z['_bootstrap'] if x is not None]
   def interval(column):
    v=sorted(x[column] for x in boot)
    return [v[max(0,math.ceil(.025*len(v))-1)],v[max(0,math.ceil(.975*len(v))-1)]] if v else None
   zz={k:v for k,v in z.items() if not k.startswith('_')};zz['bootstrap']={'replicates':replicates,'undefined':replicates-len(boot),'sparse_denominator_le_10':sum(x[0]<=10 for x in boot),'denominator_95':interval(0),'rank_95':interval(1),'lower_band_endpoint_95':interval(2),'upper_band_endpoint_95':interval(3)};data.append(zz)
  out[key]={'rows':len(rs),'statistics':data}
 return {'seed':seed,'replicates':replicates,'trial_count':len(tids),'strata':{str(k):len(v) for k,v in strata.items()},'groups':out}
def validate_allocation(rows,expected):
 seen={(r['id'],r['trial']) for r in rows}
 if len(seen)!=len(rows) or seen!=set(expected):raise ValueError('missing, duplicate or unexpected role')
def markdown(result):
 lines=['|Group|Metric|n|Missing|Below|Equal|Above|Mid-rank|95% band|','|---|---|---:|---:|---:|---:|---:|---:|---|']
 for group,v in result['groups'].items():
  for z in v['statistics']:
   lines.append('|'+ '|'.join(map(str,(group,z['metric'],z['n'],z['missing'],z['strict_below'],z['equal'],z['strict_above'],z['midrank'],z['band'])))+'|')
 return '\n'.join(lines)+'\n'
