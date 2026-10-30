import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import collections,json,pathlib,math,random,sys,time
import numpy as np
from depth667 import Reference,val
D=pathlib.Path(__file__).resolve().parent; F=json.loads((D/'FREEZE.json').read_text());ARMS=F['arms'];FEATURES=F['features'];STRATA=F['strata']
def read(p):
 with open(p) as f:
  for line in f:
   if line.strip():yield json.loads(line)
def write(p,x):pathlib.Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def populations(rows):
 seen=set();out={}
 for r in rows:
  key=(r['id'],r['trial']);assert key not in seen;seen.add(key)
  assert r['id'] in ARMS and r['language'] in ('en','fi') and len([r[f] for f in FEATURES])==16
  if r['group_corner']:out[key]=r
 return out
def score(rows,limit=None):
 corners=populations(rows); refs={}
 for scope in STRATA:
  for arm in ARMS:
   group=[r for (a,t),r in corners.items() if a==arm and (scope=='all' or scope==r['language'])]
   refs[scope,arm]=Reference([(r['trial'],[val(r[f]) for f in FEATURES]) for r in group])
 records=[]
 for (arm,trial),r in corners.items():
  if limit is not None and (arm,trial) not in limit:continue
  v=[val(r[f]) for f in FEATURES]
  for scope in ('all',r['language']):
   values={a:refs[scope,a].score(trial,v) for a in ARMS}
   records.append({'arm':arm,'trial':trial,'language':r['language'],'book':str(r['book']['id']),'scope':scope,'values':values})
 return records

def summarize(records, universe, boot=2000):
 cells={};cross={}; groups=collections.defaultdict(list)
 for r in universe:groups[(r['language'],str(r['book']['id']))].append(r['trial'])
 for k in groups:groups[k]=sorted(set(groups[k]))
 keys=[(lang,book,t) for (lang,book),ts in sorted(groups.items()) for t in ts];indices={k:i for i,k in enumerate(keys)}
 rng=np.random.default_rng(667);weights=np.zeros((boot,len(keys)),dtype=np.uint16)
 for group,ts in sorted(groups.items()):
  ix=np.array([indices[(*group,t)] for t in ts]); n=len(ix)
  for b in range(boot):weights[b,ix]=np.bincount(rng.integers(n,size=n),minlength=n)
 for scope in STRATA:
  for arm in ARMS:
   rr=[r for r in records if r['scope']==scope and r['arm']==arm];ind=[indices[r['language'],r['book'],r['trial']] for r in rr];ww=weights[:,ind].astype(np.float64)
   for ref in ARMS:
    vv=[r['values'][ref] for r in rr];ok=[v for v in vv if v is not None]
    def hist(v):return dict(sorted(collections.Counter(map(str,v)).items()))
    pvals=[v['p'] for v in ok];ct={};valid=np.array([v is not None for v in vv],dtype=float);den=ww@valid
    for threshold in (.05,.01):
     hit=sum(p<threshold for p in pvals);num=ww@np.array([v is not None and v['p']<threshold for v in vv],dtype=float);dist=num[den>0]/den[den>0]
     ct[str(threshold)]={'count':hit,'n':len(ok),'fraction':hit/len(ok) if ok else None,'bootstrap95':np.quantile(dist,[.025,.975]).tolist() if len(dist) else None}
    bins=[0,0,0,0,0,0]
    for p in pvals:bins[0 if p==0 else 1 if p<.01 else 2 if p<.05 else 3 if p<.5 else 4 if p<1 else 5]+=1
    cells['|'.join((scope,arm,ref))]={'n_targets':len(rr),'undefined':len(vv)-len(ok),'reference_sizes':hist(v['n'] for v in ok),'p_histogram_zero_0to01_01to05_05to5_5to1_1':bins,'outside_counts':hist(v['outside'] for v in ok),'target_missing_features':sum(v['target_missing'] for v in ok),'target_infinite_features':sum(v['target_inf'] for v in ok),'reference_missing_features':sum(v['ref_missing'] for v in ok),'reference_infinite_features':sum(v['ref_inf'] for v in ok),'mid_tie_count':hist(v['equal'] for v in ok),'calibration_counts_target_weighted':{str(i):sum(v['calibration'][i] for v in ok) for i in range(17)},'rejection':ct}
   for threshold in (.05,.01):
    c=collections.Counter();labels=[]
    for r in rr:
     a,b=(r['values'][x] for x in ('R_6_3','K0'))
     if a is None or b is None:label='undefined'
     else:label=('reject' if a['p']<threshold else 'accept')+'/'+('reject' if b['p']<threshold else 'accept')
     labels.append(label);c[label]+=1
    eligible=np.array([x!='undefined' for x in labels],dtype=float);den=ww@eligible;intervals={}
    for label in ('accept/accept','accept/reject','reject/accept','reject/reject'):
     numer=ww@np.array([x==label for x in labels],dtype=float);dist=numer[den>0]/den[den>0];intervals[label]=np.quantile(dist,[.025,.975]).tolist() if len(dist) else None
    cross['|'.join((scope,arm,str(threshold)))]={'counts':dict(c),'bootstrap95':intervals}
 return {'cells':cells,'cross_R_K':cross,'bootstrap_replicates':boot,'bootstrap_source_blocks':len(keys),'bootstrap_conditions':'within language/book all source blocks, including no-target blocks; references fixed'}

def markdown(s):
 lines=['|Scope|Target|Reference|Targets|Undefined|p < .05|p < .01|','|---|---|---|---:|---:|---|---|']
 for a,b,d in ((a,b,d) for a in STRATA for b in ARMS for d in ARMS):
  c=s['cells']['|'.join((a,b,d))]; fmt=lambda z: 'undefined' if z['fraction'] is None else f"{z['count']}/{z['n']} ({z['fraction']:.4f}; {z['bootstrap95'][0]:.4f}–{z['bootstrap95'][1]:.4f})"
  lines.append('|'+ '|'.join([a,b,d,str(c['n_targets']),str(c['undefined']),fmt(c['rejection']['0.05']),fmt(c['rejection']['0.01'])])+'|')
 return '\n'.join(lines)+'\n'
