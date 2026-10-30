"""Paired-block descriptive consumer. No imports from step 651 reducers."""
import collections,random,statistics
import numpy as np
ARMS=['K0']+[f'R_{k}_3' for k in range(3,9)]
FLOORS=['passages','extras','closures','noncommuting','triangle_agreements']
FIELDS=['joint','C5','S2','E8']+[f'occ{i}' for i in range(5)]+['floor_'+f for f in FLOORS]
CONTRASTS=list(dict.fromkeys([(f'R_{k+1}_3',f'R_{k}_3') for k in range(3,8)]+[(f'R_{k}_3','R_6_3') for k in (3,4,5,7,8)]))
def consume(rows,n,replicates=10000):
 by={(r['trial'],r['id']):r for r in rows}; ids=sorted({r['trial'] for r in rows})
 if len(rows)!=7*n or len(by)!=len(rows) or len(ids)!=n or any((t,a) not in by for t in ids for a in ARMS):raise ValueError('missing, duplicate, or empty allocation')
 groups=collections.defaultdict(list)
 for i,t in enumerate(ids):
  values={(by[t,a]['language'],str(by[t,a]['book']['id'] if isinstance(by[t,a]['book'],dict) else by[t,a]['book'])) for a in ARMS}
  if len(values)!=1:raise ValueError('unpaired source strata')
  groups[next(iter(values))].append(i)
 rng=random.Random(651900321); selection=np.array([[rng.choice(v) for v in groups.values() for _ in v] for _ in range(replicates)],dtype=int)
 def ci(v):
  v=np.sort(v); return [float(v[int(.025*(len(v)-1))]),float(v[int(.975*(len(v)-1))])]
 def value(t,a,field):
  r=by[t,a]
  return r['hits'][field[6:]] if field.startswith('floor_') else r['occupancies'][int(field[3:])] if field.startswith('occ') else r[field]
 contrasts=[]
 for a,b in CONTRASTS:
  for field in FIELDS:
   pairs=[(value(t,a,field),value(t,b,field)) for t in ids]
   dif=None if any(x is None or y is None for x,y in pairs) else np.array([float(x)-float(y) for x,y in pairs])
   contrasts.append({'a':a,'b':b,'metric':field,'mean':None if dif is None else float(dif.mean()),'bootstrap95':None if dif is None else ci(dif[selection].mean(axis=1))})
 slopes=np.array([sum((k-5.5)*by[t,f'R_{k}_3']['S2'] for k in range(3,9))/17.5 for t in ids]);slope={'mean_S2_per_k':float(slopes.mean()),'bootstrap95':ci(slopes[selection].mean(axis=1))}
 out={}
 def median(seq):
  v=[x for x in seq if x is not None];return statistics.median(v) if v else None
 for lang in ('all','en','fi'):
  out[lang]={}
  for a in ARMS:
   r=[x for x in rows if x['id']==a and (lang=='all' or x['language']==lang)]
   out[lang][a]={'n':len(r),'floor_hits':{f:sum(x['hits'][f] for x in r) for f in FLOORS},'J5':sum(x['joint'] for x in r),'C5':sum(x['C5'] for x in r),'doubles':sum(x['doubles'] for x in r),'S2':median(x['S2'] for x in r),'E8':median(x['E8'] for x in r),'undefined_E8':sum(x['E8'] is None for x in r),'occupancies':[median(x['occupancies'][i] for x in r) for i in range(5)],'undefined_occupancies':[sum(x['occupancies'][i] is None for x in r) for i in range(5)],'closures_UNKNOWN':sum(x['closure_status']=='UNKNOWN' for x in r),'J5_upper':sum(x.get('joint_upper',x['joint']) for x in r),'C5_upper':sum(x.get('C5_upper',x['C5']) for x in r),'action_support_counts':dict(collections.Counter(str(y) for x in r for y in x.get('support',{}).get('action_support',[]))),'moved_set_counts':dict(collections.Counter(str(y) for x in r for y in x.get('support',{}).get('moved_sets',[]))),'max_offsets':median(x['max_offsets'] for x in r)}
 reversals={}
 for lang,arms in out.items():
  reversals[lang]={}
  for field in ['J5','C5','S2','E8']+[f'occ{i}' for i in range(5)]:
   vals=[arms[f'R_{k}_3']['occupancies'][int(field[3:])] if field.startswith('occ') else arms[f'R_{k}_3'][field] for k in range(3,9)]
   reversals[lang][field]=[{'from_k':k,'to_k':k+1,'difference':vals[k-2]-vals[k-3] if vals[k-2] is not None and vals[k-3] is not None else None} for k in range(3,8)]
 return {'reversals':reversals,'arms':out,'contrasts':contrasts,'slope':slope,'strata':{str(k):len(v) for k,v in groups.items()},'bootstrap_seed':651900321,'bootstrap_replicates':replicates}

def paired_details(rows):
 by={(r['trial'],r['id']):r for r in rows}; trials=sorted({r['trial'] for r in rows});out={}
 for a,b in CONTRASTS:
  for field in FIELDS:
   def v(r):return r['hits'][field[6:]] if field.startswith('floor_') else r['occupancies'][int(field[3:])] if field.startswith('occ') else r[field]
   categories={'gains':[],'losses':[],'ties':[],'missing':[]}
   for t in trials:
    x,y=v(by[t,a]),v(by[t,b]);cat='missing' if x is None or y is None else 'gains' if x>y else 'losses' if x<y else 'ties';categories[cat].append(t)
   out[f'{a}-{b}:{field}']=categories
 return out

def render(status,rows,n):
 if status!='DESCRIPTIVE':return {'status':status,'summary':None},f'Status: {status}; no descriptive result.\n'
 result=consume(rows,n);s=['| Language | Arm | Floor hits P/X/C/NC/T | J5 | C5 | S2 | E8 | Occupancy bins 1–4 / 5–8 / 9–16 / 17–32 / 33–64 |','|---|---|---|---:|---:|---:|---:|---|']
 for lang,arms in result['arms'].items():
  for a,v in arms.items():s.append(f"| {lang} | {a} | {'/'.join(str(x) for x in v['floor_hits'].values())} | {v['J5']}/{v['n']} | {v['C5']}/{v['n']} | {v['S2']} | {v['E8']} | {' / '.join(str(x) for x in v['occupancies'])} |")
 return {'status':status,'summary':result},'\n'.join(s)+'\n'
