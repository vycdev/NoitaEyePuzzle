"""Canonical descriptive reporting over saved whole-block rows."""
import collections,json,statistics,random
from reducers651 import FLOORS
ARMS=['K0']+[f'R_{k}_3' for k in range(3,9)]
def book(r):
 b=r['book'];return str(b['id'] if isinstance(b,dict) else b)
def report(rows,n,bootstrap=10000):
 if len(rows)!=n*7:raise ValueError('missing or empty rows')
 by={(r['trial'],r['id']):r for r in rows};trials=sorted(set(r['trial'] for r in rows));assert len(by)==len(rows) and len(trials)==n and all((t,a) in by for t in trials for a in ARMS)
 for t in trials:assert len({(by[t,a]['language'],book(by[t,a])) for a in ARMS})==1
 strata=collections.defaultdict(list)
 for t in trials:strata[(by[t,'K0']['language'],book(by[t,'K0']))].append(t)
 import numpy as np
 metrics=['joint','C5','S2','E8']+['occ'+str(i) for i in range(5)]+['floor_'+f for f in FLOORS]
 contrasts=[(f'R_{k+1}_3',f'R_{k}_3') for k in range(3,8)]+[(f'R_{k}_3','R_6_3') for k in (3,4,5,7,8)]
 def val(t,a,field):
  r=by[t,a]
  if field.startswith('floor_'):return float(r['hits'][field[6:]])
  if field.startswith('occ'):return r['occupancies'][int(field[3:])]
  return r[field]
 index={t:i for i,t in enumerate(trials)};rng=random.Random(651900321)
 selected=np.array([[index[rng.choice(ids)] for ids in strata.values() for __ in ids] for _ in range(bootstrap)],dtype=int)
 def ci(x):
  x=np.sort(x);return [float(x[int(.025*(len(x)-1))]),float(x[int(.975*(len(x)-1))])]
 observed={};intervals={}
 for a,b in contrasts:
  for field in metrics:
   values=[(val(t,a,field),val(t,b,field)) for t in trials];key=(a,b,field)
   if any(x is None or y is None for x,y in values):observed[key]=None;intervals[key]=None;continue
   dif=np.array([float(x)-float(y) for x,y in values]);observed[key]=float(dif.mean());intervals[key]=ci(dif[selected].mean(axis=1))
 slopes=np.array([sum((k-5.5)*by[t,f'R_{k}_3']['S2'] for k in range(3,9))/17.5 for t in trials]);slope_mean=float(slopes.mean());slope_ci=ci(slopes[selected].mean(axis=1))
 out={}
 for lang in ('all','en','fi'):
  out[lang]={}
  for a in ARMS:
   r=[x for x in rows if x['id']==a and (lang=='all' or x['language']==lang)]
   def med(v):
    v=[x for x in v if x is not None];return statistics.median(v) if v else None
   out[lang][a]=dict(n=len(r),floor_hits={f:sum(x['hits'][f] for x in r) for f in FLOORS},J5=sum(x['joint'] for x in r),C5=sum(x['C5'] for x in r),doubles=sum(x['doubles'] for x in r),S2=med([x['S2'] for x in r]),E8=med([x['E8'] for x in r]),undefined_E8=sum(x['E8'] is None for x in r),occupancies=[med([x['occupancies'][i] for x in r]) for i in range(5)],undefined_occupancies=[sum(x['occupancies'][i] is None for x in r) for i in range(5)],closures_UNKNOWN=sum(x['closure_status']=='UNKNOWN' for x in r),J5_upper=sum(x.get('joint_upper',x['joint']) for x in r),C5_upper=sum(x.get('C5_upper',x['C5']) for x in r),action_support_counts=dict(collections.Counter(str(y) for x in r for y in x.get('support',{}).get('action_support',[]))),moved_set_counts=dict(collections.Counter(str(y) for x in r for y in x.get('support',{}).get('moved_sets',[]))),max_offsets=med([x['max_offsets'] for x in r]))
 reversals={}
 for lang,arms in out.items():
  reversals[lang]={}
  for field in ('J5','C5','S2','E8'):
   values=[arms[f'R_{k}_3'][field] for k in range(3,9)];reversals[lang][field]=[{'from_k':k,'to_k':k+1,'difference':values[k-2]-values[k-3] if values[k-2] is not None and values[k-3] is not None else None} for k in range(3,8)]
  for i in range(5):
   values=[arms[f'R_{k}_3']['occupancies'][i] for k in range(3,9)];reversals[lang][f'occ{i}']=[{'from_k':k,'to_k':k+1,'difference':values[k-2]-values[k-3] if values[k-2] is not None and values[k-3] is not None else None} for k in range(3,8)]
 return {'reversals':reversals,'arms':out,'contrasts':[{'a':a,'b':b,'metric':f,'mean':v,'bootstrap95':intervals[a,b,f]} for (a,b,f),v in observed.items()],'slope':{'mean_S2_per_k':slope_mean,'bootstrap95':slope_ci},'strata':{str(k):len(v) for k,v in strata.items()},'bootstrap_seed':651900321,'bootstrap_replicates':bootstrap}
def markdown(z):
 s=['| Language | Arm | Floor hits P/X/C/NC/T | J5 | C5 | S2 | E8 | Occupancy bins 1–4 / 5–8 / 9–16 / 17–32 / 33–64 |','|---|---|---|---:|---:|---:|---:|---|']
 for lang,arms in z['arms'].items():
  for a,v in arms.items():s.append(f"| {lang} | {a} | {'/'.join(str(x) for x in v['floor_hits'].values())} | {v['J5']}/{v['n']} | {v['C5']}/{v['n']} | {v['S2']} | {v['E8']} | {' / '.join(str(x) for x in v['occupancies'])} |")
 return '\n'.join(s)+'\n'
def render_status(status,rows,n,bootstrap=10000):
 if status in ('FAILED_CONTROL','UNPOWERED_RUNTIME'):
  return {'status':status,'summary':None},f'Status: {status}; no descriptive result.\n'
 z=report(rows,n,bootstrap);return {'status':'DESCRIPTIVE','summary':z},markdown(z)
