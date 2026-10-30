"""Production descriptive consumer; all roles resampled as source blocks."""
from common704 import *
import numpy as np
from counters704 import fraction_ratio
EVENTS=(*FLOORS,'joint','corner','Q','E','run13')
FEATURES=('R','J','M','S2','E8','flatness','b','bc','Lmax',*('occ'+str(i) for i in range(5)))
QPS=(.025,.5,.975)
def values(r,f):return r['occupancy'][int(f[3:])] if f.startswith('occ') else r[f]
def event(r,f):return r['hits'][f] if f in FLOORS else r[f]
def numeric(x):return math.inf if x=='INF' else x
def nq(xs,p):
 v=sorted(numeric(x) for x in xs if x is not None)
 if not v:return None
 x=v[max(0,math.ceil(p*len(v))-1)];return 'INF' if x==math.inf else x
def bands(xs):return [nq(xs,p) for p in QPS]
def pooled_h(v):
 first=[sum(r['first_counts'][k] for r in v) for k in range(8)];risk=[sum(r['risk_counts'][k] for r in v) for k in range(8)]
 e=fraction_ratio(sum(first[:4]),sum(risk[:4]));l=fraction_ratio(sum(first[4:]),sum(risk[4:]))
 return fraction_ratio(l,e) if e is not None and l is not None else None

def summarize(rs):
 out={}
 for scope in ('all','en','fi'):
  out[scope]={}
  for role in ORDER:
   allrows=[r for r in rs if r['id']==role and (scope=='all' or r['language']==scope)]
   if not allrows:continue
   v=[r for r in allrows if r['status']=='SUCCESS'];n=len(allrows);caps=n-len(v);corners=[r for r in v if r['corner']]
   z=dict(allocated=n,successful=len(v),caps=caps,books=dict(collections.Counter(str(r['book']['book'] if 'book' in r['book'] else r['book'].get('id')) for r in allrows)),events={},features={},doubles=sum(r['doubles'] for r in v),closure_UNKNOWN=sum(r['closure_status']=='UNKNOWN' for r in v),triangle_conflicts=sum(r['triangle_conflicts'] for r in v),binding_floors=[],H=pooled_h(v),H_rows=dict(undefined=sum(r['H'] is None for r in v),positive_infinity=sum(r['H']=='INF' for r in v)),passage_lengths=dict(sum((collections.Counter(r['passage_histogram']) for r in v),collections.Counter())),component_sizes=dict(sum((collections.Counter(r['component_histogram']) for r in v),collections.Counter())))
   for f in EVENTS:
    k=sum(bool(event(r,f)) for r in v);z['events'][f]=dict(count=k,allocated=n,caps=caps,rate=k/n if not caps else None,completion_rate_bounds=[k/n,(k+caps)/n],exact95_envelope=[cp(k,n)[0],cp(k+caps,n)[1]])
   z['binding_floors']=[f for f in FLOORS if z['events'][f]['count']==min(z['events'][g]['count'] for g in FLOORS)]
   z['failures']={f:len(v)-z['events'][f]['count'] for f in FLOORS}
   for f in FEATURES:
    x=[values(r,f) for r in v];c=[values(r,f) for r in corners];z['features'][f]=dict(overall=bands(x),corners=bands(c),undefined=sum(y is None for y in x),corner_undefined=sum(y is None for y in c),unobserved_caps=caps)
   for key in ('lag_counts','opportunities','first_counts','risk_counts'):z[key]=[sum(r[key][k] for r in v) for k in range(64)]
   z['occupancy_pooled']=[fraction_ratio(sum(z['lag_counts'][a:b]),sum(z['opportunities'][a:b])) for a,b in BINS]
   out[scope][role]=z
 return out

def metrics(rs):
 """Actual bootstrap consumer: rates, corner selections, medians, pooled hazards."""
 out={}
 for scope in ('all','en','fi'):
  rr=[r for r in rs if scope=='all' or r['language']==scope]
  by={(r['trial'],r['id']):r for r in rr}
  for role in ORDER:
   allv=[r for r in rr if r['id']==role];v=[r for r in allv if r['status']=='SUCCESS'];n=len(allv)
   if not n:continue
   prefix=scope+'/'+role+'/'
   for f in EVENTS:out[prefix+f]=sum(bool(event(r,f)) for r in v)/n if len(v)==n else None
   for f in FEATURES:
    out[prefix+f+'_median']=nq([values(r,f) for r in v],.5)
    if f in TARGET:
     for p,tag in zip(QPS,('q025','median','q975')):out[prefix+'corner_'+f+'_'+tag]=nq([r[f] for r in v if r['corner']],p)
   out[prefix+'H']=pooled_h(v)
  contrasts=[('EDGE_SUM','K0'),('EDGE_FOLD','K0'),('EDGE_FOLD','EDGE_SUM'),*[(a,a+'_NULL') for a in ARMS]]
  for a,b in contrasts:
   trials=sorted({r['trial'] for r in rr if r['id']==a}&{r['trial'] for r in rr if r['id']==b})
   if not trials:continue
   prefix=scope+'/'+a+'-minus-'+b+'/'
   for f in EVENTS:
    lo=hi=0
    for t in trials:
     x,y=by[t,a],by[t,b]
     xv=int(event(x,f)) if x['status']=='SUCCESS' else None;yv=int(event(y,f)) if y['status']=='SUCCESS' else None
     lo+=(xv if xv is not None else 0)-(yv if yv is not None else 1);hi+=(xv if xv is not None else 1)-(yv if yv is not None else 0)
    out[prefix+f]=lo/len(trials) if lo==hi else None
    out[prefix+f+'_lower']=lo/len(trials);out[prefix+f+'_upper']=hi/len(trials)
   for f in ('R','J','M','S2','flatness','b','bc'):
    ds=[values(by[t,a],f)-values(by[t,b],f) for t in trials if by[t,a]['status']==by[t,b]['status']=='SUCCESS' and values(by[t,a],f) is not None and values(by[t,b],f) is not None]
    out[prefix+f+'_paired_median']=nq(ds,.5);out[prefix+f+'_paired_mean']=statistics.mean(ds) if ds else None
  # A zero/zero E ratio is unidentified, not zero or one.
  for a in ARMS[:2]:
   x=[r for r in rr if r['id']=='K0' and r['status']=='SUCCESS'];y=[r for r in rr if r['id']==a and r['status']=='SUCCESS'];k=sum(r['E'] for r in x);z=sum(r['E'] for r in y)
   out[scope+'/'+a+'/E_ratio_K0_over_arm']=fraction_ratio(k/len(x),z/len(y)) if x and y else None
 return out

def make_plan(rs,draws=2000,seed=704090000):
 trials=sorted({r['trial'] for r in rs});by=collections.defaultdict(list)
 for r in rs:by[r['trial']].append(r)
 groups=collections.defaultdict(list)
 for i,t in enumerate(trials):
  r=by[t][0];availability=tuple(sorted(z['id'] for z in by[t] if z['control']));book=r['book'].get('book',r['book'].get('id'))
  groups[(r['language'],str(book),availability)].append(i)
 rng=np.random.default_rng(seed);plan=np.empty((draws,len(trials)),dtype=np.int32)
 for indices in groups.values():
  z=np.asarray(indices);plan[:,indices]=z[rng.integers(0,len(z),size=(draws,len(z)))]
 return trials,plan,dict(seed=seed,draws=draws,strata=[dict(language=k[0],book=k[1],null_availability=list(k[2]),n=len(v)) for k,v in groups.items()])

def bootstrap(rs,base,draws=2000,seed=704090000):
 trials,plan,meta=make_plan(rs,draws,seed);np.save(base/'resample_plan.npy',plan);by=collections.defaultdict(list)
 for r in rs:by[r['trial']].append(r)
 point=metrics(rs);dist={k:[] for k in point};tick=time.monotonic()
 # Clone trial indices so duplicate sampled blocks remain distinct in paired joins.
 for iteration,indices in enumerate(plan):
  sample=[]
  for synthetic,i in enumerate(indices):sample.extend(dict(r,trial=synthetic) for r in by[trials[int(i)]])
  m=metrics(sample);assert m.keys()==point.keys()
  for k,x in m.items():dist[k].append(x)
  if (iteration+1)%250==0:print('bootstrap',iteration+1,flush=True)
 save('BOOTSTRAP_KEYS.json',list(dist),base);np.save(base/'bootstrap_draws.npy',np.asarray([[math.nan if dist[k][i] is None else numeric(dist[k][i]) for k in dist] for i in range(draws)]))
 result={k:dict(point=point[k],percentile95=[nq(v,.025),nq(v,.975)],undefined_draws=sum(x is None for x in v),infinite_draws=sum(x=='INF' for x in v),draws=draws) for k,v in dist.items()}
 save('BOOTSTRAP.json',dict(meta=meta,seconds=time.monotonic()-tick,statistics=result),base);return result

def markdown(z):
 lines=['|Scope|Role|Allocated / success / caps|Floor hits P/X/C/NC/T; binding|Joint|Corner|Q|E|R/J/M median|S2/E8 median|13-run|','|---|---|---|---|---|---|---|---|---|---|---|']
 for scope in ('all','en','fi'):
  for role in ORDER:
   if role not in z[scope]:continue
   v=z[scope][role];ev=v['events'];feat=v['features']
   lines.append('|'+ '|'.join(map(str,[scope,role,f"{v['allocated']}/{v['successful']}/{v['caps']}",'/'.join(str(ev[f]['count']) for f in FLOORS)+';'+','.join(v['binding_floors']),*[str(ev[f]['count'])+'/'+str(v['allocated']) for f in ('joint','corner','Q','E')],'/'.join(str(feat[f]['overall'][1]) for f in TARGET),'/'.join(str(feat[f]['overall'][1]) for f in ('S2','E8')),str(ev['run13']['count'])+'/'+str(v['allocated'])]))+'|')
 return '\n'.join(lines)+'\n'

def run(rs,base,boot=True):
 z=summarize(rs);save('SUMMARY.json',z,base);(base/'TABLES.md').write_text(markdown(z));save('POINT_METRICS.json',metrics(rs),base)
 if boot:bootstrap(rs,base)
 return z
