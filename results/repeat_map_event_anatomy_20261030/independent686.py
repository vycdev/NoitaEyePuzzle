"""Second consumer built from serialized rows; no producer imports."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
import collections,json,math,pathlib,numpy as np
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3');SCOPES=('all','en','fi')
FEATURES=('R','J','M','S2','E8','early_occupancy','next_occupancy','occupancy_difference','passages_margin','extras_margin','closures_margin','noncommuting_margin','triangle_margin','Lmax')
def pick(xs,f):
 xs=sorted(xs)
 return xs[max(0,math.ceil(len(xs)*f)-1)] if xs else None
def run(rows,reps=2000):
 keys=set();trialmeta={}
 for r in rows:
  k=(r['trial'],r['arm']);assert k not in keys;keys.add(k)
  m=(r['language'],r['book']);assert trialmeta.get(r['trial'],m)==m;trialmeta[r['trial']]=m
 ts=sorted(trialmeta);pos={t:i for i,t in enumerate(ts)};strata=collections.defaultdict(list)
 for t in trialmeta:strata[trialmeta[t]].append(pos[t])
 rand=np.random.default_rng(6862026);w=np.zeros((reps,len(ts)),dtype=np.uint16)
 for group in sorted(strata.values(),key=lambda x:x[0]):
  index=np.array(sorted(group));sample=rand.integers(0,len(index),size=(reps,len(index)))
  for row in range(reps):w[row,index]=np.bincount(sample[row],minlength=len(index))
 data={'seed':6862026,'resamples':reps,'blocks':len(ts),'strata':{str(k):len(v) for k,v in sorted(strata.items())},'tables':{},'event_ids':sorted([[r['trial'],r['arm']] for r in rows if r['E']])}
 def medians(group,f):
  pairs=sorted((r[f],pos[r['trial']]) for r in group if r[f] is not None)
  if not pairs:return np.full(reps,np.nan)
  values=np.array([p[0] for p in pairs]);matrix=w[:,[p[1] for p in pairs]];cum=matrix.cumsum(axis=1);total=cum[:,-1];loc=(cum>=((total+1)//2)[:,None]).argmax(axis=1);out=values[loc].astype(float);out[total==0]=np.nan;return out
 for arm in ARMS:
  for scope in SCOPES:
   included=[x for x in rows if x['arm']==arm and (scope=='all' or x['language']==scope)];sel={name:[r for r in included if r['C'] and bool(r['E'])==flag] for name,flag in (('E',True),('non_E_C',False))};rec={'all_carriers':len(included),'groups':{},'differences':{}}
   for name,group in sel.items():
    stat={}
    for f in FEATURES:
     v=[r[f] for r in group if r[f] is not None];stat[f]={'defined':len(v),'undefined':len(group)-len(v),'median':pick(v,.5),'central95':[pick(v,.025),pick(v,.975)]}
    rec['groups'][name]={'n':len(group),'features':stat}
   for f in FEATURES:
    x=rec['groups']['E']['features'][f]['median'];y=rec['groups']['non_E_C']['features'][f]['median'];diff=medians(sel['E'],f)-medians(sel['non_E_C'],f);valid=diff[np.isfinite(diff)].tolist();rec['differences'][f]={'median_difference':None if x is None or y is None else x-y,'bootstrap_central95':[pick(valid,.025),pick(valid,.975)],'undefined_resamples':reps-len(valid)}
   data['tables'][arm+'/'+scope]=rec
 return data
def markdown(z):
 s=['# Selected-group descriptive summaries','','| Arm | Scope | E | Other corners | E8 median E / other | S2 median E / other |','|---|---|---:|---:|---:|---:|']
 for arm in ARMS:
  for scope in SCOPES:
   a=z['tables'][arm+'/'+scope]['groups'];e=a['E'];c=a['non_E_C'];s.append('| {} | {} | {} | {} | {} / {} | {} / {} |'.format(arm,scope,e['n'],c['n'],e['features']['E8']['median'],c['features']['E8']['median'],e['features']['S2']['median'],c['features']['S2']['median']))
 return '\n'.join(s)+'\n'
def events(rows):
 selected=sorted([r for r in rows if r['E']],key=lambda x:(ARMS.index(x['arm']),x['trial']));cnt={a:{s:{'n':0,'at_or_below':0,'undefined':0} for s in SCOPES} for a in ARMS}
 for r in selected:
  for scope in ('all',r['language']):
   v=cnt[r['arm']][scope];v['n']+=1
   if r['E8_denominator']==0:v['undefined']+=1
   elif r['E8_numerator']*1000<=227*r['E8_denominator']:v['at_or_below']+=1
 return {'events':selected,'counts':cnt}
def events_markdown(z):
 lines=['# Event inventory','','| Arm | Scope | E | E8 ≤ 227/1000 | E8 undefined |','|---|---|---:|---:|---:|']
 for a in ARMS:
  for s in SCOPES:
   c=z['counts'][a][s];lines.append('| {} | {} | {} | {} | {} |'.format(a,s,c['n'],c['at_or_below'],c['undefined']))
 lines+=['','| Trial | Arm | Language / book | R/J/M | S2 | E8 exact | Early hits/opportunities | Next hits/opportunities | Lmax and pair / inclusive positions / lags | Runs ≥13 |','|---:|---|---|---|---:|---|---|---|---|---|']
 for r in z['events']:
  runs='; '.join('{} {}–{} lag {}–{}'.format(x['pair'],x['start'],x['end'],x['lag_start'],x['lag_end']) for x in r['maximal_runs'] if x['length']>=13) or '—'
  matches=[x for x in r['maximal_runs'] if x['length']==r['Lmax']]
  maxima=('{} {}–{} lag {}–{} ({} tied)'.format(matches[0]['pair'],matches[0]['start'],matches[0]['end'],matches[0]['lag_start'],matches[0]['lag_end'],len(matches)) if matches else '—')
  lines.append('| {} | {} | {} / {} | {}/{}/{} | {} | {}/{} | {}/{} | {}/{} | {}: {} | {} |'.format(r['trial'],r['arm'],r['language'],r['book'],r['R'],r['J'],r['M'],r['S2'],r['E8_numerator'],r['E8_denominator'],r['early_hits'],r['early_opportunities'],r['next_hits'],r['next_opportunities'],r['Lmax'],maxima,runs))
 return '\n'.join(lines)+'\n'
def closure_counts(rows):
 out={}
 for a in ARMS:
  for scope in SCOPES:
   for name in ('E','non_E_C'):
    counts={'n':0,'EXACT':0,'AT_LEAST':0,'UNKNOWN':0,'other':0}
    for r in rows:
     if r['arm']!=a or (scope!='all' and r['language']!=scope) or not r['C'] or bool(r['E'])!=(name=='E'):continue
     counts['n']+=1;status=r['closure_status'];counts[status if status in ('EXACT','AT_LEAST','UNKNOWN') else 'other']+=1
    out[a+'/'+scope+'/'+name]=counts
 return out
