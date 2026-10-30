"""Independent saved-row report reconstruction. Never calls main aggregation."""
from common704 import *
import numpy as np
from scipy.stats import beta
EV=tuple(FLOORS)+('joint','corner','Q','E','run13')
FS=('R','J','M','S2','E8','flatness','b','bc','Lmax','occ0','occ1','occ2','occ3','occ4')
def at(r,k):return r['occupancy'][int(k[-1])] if k[:3]=='occ' else r[k]
def flag(r,k):return bool(r['hits'][k]) if k in FLOORS else bool(r[k])
def order(xs,p):
 v=[float('inf') if x=='INF' else x for x in xs if x is not None];v.sort()
 if not v:return None
 k=next(i for i in range(len(v)) if i+1>=len(v)*p);x=v[k];return 'INF' if math.isinf(x) else x

def confidence(k,n):
 return [0. if k==0 else float(beta.isf(.975,k,n+1-k)),1. if k==n else float(beta.isf(.025,k+1,n-k))]
def ratio(a,b):
 if not b:return 'INF' if a else None
 return a/b

def hazard(v):
 a=b=c=d=0
 for r in v:
  a+=sum(r['first_counts'][0:4]);b+=sum(r['risk_counts'][0:4]);c+=sum(r['first_counts'][4:8]);d+=sum(r['risk_counts'][4:8])
 if not b or not d:return None
 return ratio(c/d,a/b)

def independent_metrics(rs):
 z={}
 for scope in ('all','en','fi'):
  byrole={role:[r for r in rs if r['id']==role and (scope=='all' or r['language']==scope)] for role in ORDER}
  for role,rows_ in byrole.items():
   if not rows_:continue
   ok=[r for r in rows_ if r['status']=='SUCCESS'];prefix=scope+'/'+role+'/'
   for f in EV:z[prefix+f]=sum(flag(r,f) for r in ok)/len(rows_) if len(ok)==len(rows_) else None
   for f in FS:
    z[prefix+f+'_median']=order([at(r,f) for r in ok],.5)
    if f in ('R','J','M'):
     for q,tag in ((.025,'q025'),(.5,'median'),(.975,'q975')):z[prefix+'corner_'+f+'_'+tag]=order([at(r,f) for r in ok if r['corner']],q)
   z[prefix+'H']=hazard(ok)
  for a,b in [('EDGE_SUM','K0'),('EDGE_FOLD','K0'),('EDGE_FOLD','EDGE_SUM'),('EDGE_SUM','EDGE_SUM_NULL'),('EDGE_FOLD','EDGE_FOLD_NULL'),('K0','K0_NULL')]:
   left={r['trial']:r for r in byrole[a]};right={r['trial']:r for r in byrole[b]};pairs=[(left[t],right[t]) for t in sorted(left.keys()&right.keys())]
   if not pairs:continue
   prefix=scope+'/'+a+'-minus-'+b+'/'
   for f in EV:
    bounds=[]
    for x,y in pairs:
     xv=[int(flag(x,f))]*2 if x['status']=='SUCCESS' else [0,1];yv=[int(flag(y,f))]*2 if y['status']=='SUCCESS' else [0,1];bounds.append((xv[0]-yv[1],xv[1]-yv[0]))
    lo=sum(x[0] for x in bounds)/len(bounds);hi=sum(x[1] for x in bounds)/len(bounds)
    z[prefix+f]=lo if lo==hi else None;z[prefix+f+'_lower']=lo;z[prefix+f+'_upper']=hi
   for f in ('R','J','M','S2','flatness','b','bc'):
    ds=[at(x,f)-at(y,f) for x,y in pairs if x['status']==y['status']=='SUCCESS' and at(x,f) is not None and at(y,f) is not None]
    z[prefix+f+'_paired_median']=order(ds,.5);z[prefix+f+'_paired_mean']=sum(ds)/len(ds) if ds else None
  for a in ('EDGE_SUM','EDGE_FOLD'):
   x=[r for r in byrole['K0'] if r['status']=='SUCCESS'];y=[r for r in byrole[a] if r['status']=='SUCCESS'];z[scope+'/'+a+'/E_ratio_K0_over_arm']=ratio(sum(r['E'] for r in x)/len(x),sum(r['E'] for r in y)/len(y)) if x and y else None
 return z

def equal(a,b,path=''):
 if isinstance(a,dict):
  assert a.keys()==b.keys(),(path,a.keys()^b.keys())
  for k in a:equal(a[k],b[k],path+'/'+k)
 elif isinstance(a,list):
  assert len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):equal(x,y,path+'/'+str(i))
 elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):assert math.isclose(a,b,abs_tol=2e-10,rel_tol=2e-12),(path,a,b)
 else:assert a==b,(path,a,b)

def rebuild(rs,base,boot=True):
 start=time.monotonic();z={};md=['|Scope|Role|Allocated / success / caps|Floor hits P/X/C/NC/T; binding|Joint|Corner|Q|E|R/J/M median|S2/E8 median|13-run|','|---|---|---|---|---|---|---|---|---|---|---|']
 for scope in ('all','en','fi'):
  z[scope]={}
  for role in ORDER:
   rr=[r for r in rs if r['id']==role and (scope=='all' or r['language']==scope)]
   if not rr:continue
   v=[r for r in rr if r['status']=='SUCCESS'];c=[r for r in v if r['corner']];n=len(rr);caps=n-len(v);ev={}
   for f in EV:
    k=sum(flag(r,f) for r in v);ev[f]={'count':k,'allocated':n,'caps':caps,'rate':k/n if not caps else None,'completion_rate_bounds':[k/n,(k+caps)/n],'exact95_envelope':[confidence(k,n)[0],confidence(k+caps,n)[1]]}
   feat={f:dict(overall=[order([at(r,f) for r in v],p) for p in (.025,.5,.975)],corners=[order([at(r,f) for r in c],p) for p in (.025,.5,.975)],undefined=sum(at(r,f) is None for r in v),corner_undefined=sum(at(r,f) is None for r in c),unobserved_caps=caps) for f in FS}
   lengths=collections.Counter();components=collections.Counter()
   for r in v:lengths.update(r['passage_histogram']);components.update(r['component_histogram'])
   binding=[f for f in FLOORS if ev[f]['count']==min(ev[g]['count'] for g in FLOORS)]
   item=dict(allocated=n,successful=len(v),caps=caps,books=dict(collections.Counter(str(r['book'].get('book',r['book'].get('id'))) for r in rr)),events=ev,features=feat,doubles=sum(r['doubles'] for r in v),closure_UNKNOWN=sum(r['closure_status']=='UNKNOWN' for r in v),triangle_conflicts=sum(r['triangle_conflicts'] for r in v),binding_floors=binding,H=hazard(v),H_rows=dict(undefined=sum(r['H'] is None for r in v),positive_infinity=sum(r['H']=='INF' for r in v)),passage_lengths=dict(lengths),component_sizes=dict(components),failures={f:len(v)-ev[f]['count'] for f in FLOORS})
   for key in ('lag_counts','opportunities','first_counts','risk_counts'):item[key]=[sum(r[key][i] for r in v) for i in range(64)]
   item['occupancy_pooled']=[ratio(sum(item['lag_counts'][a:b]),sum(item['opportunities'][a:b])) for a,b in BINS];z[scope][role]=item
   cells=[scope,role,str(n)+'/'+str(len(v))+'/'+str(caps),'/'.join(str(ev[f]['count']) for f in FLOORS)+';'+','.join(binding)]
   cells.extend(str(ev[f]['count'])+'/'+str(n) for f in ('joint','corner','Q','E'));cells.extend(['/'.join(str(feat[f]['overall'][1]) for f in ('R','J','M')),'/'.join(str(feat[f]['overall'][1]) for f in ('S2','E8')),str(ev['run13']['count'])+'/'+str(n)]);md.append('|'+ '|'.join(cells)+'|')
 equal(load(base/'SUMMARY.json'),z,'summary');assert (base/'TABLES.md').read_text()=='\n'.join(md)+'\n';equal(load(base/'POINT_METRICS.json'),independent_metrics(rs),'point')
 checks=0
 if boot:
  plan=np.load(base/'resample_plan.npy');dist=np.load(base/'bootstrap_draws.npy');keys=load(base/'BOOTSTRAP_KEYS.json');stats=load(base/'BOOTSTRAP.json');trials=sorted({r['trial'] for r in rs});blocks={t:[r for r in rs if r['trial']==t] for t in trials};allcols=[[] for _ in keys]
  for draw,indices in enumerate(plan):
   sample=[]
   for new,i in enumerate(indices):sample.extend({**r,'trial':new} for r in blocks[trials[int(i)]])
   m=independent_metrics(sample);assert set(keys)==m.keys()
   for col,k in enumerate(keys):
    value=m[k];actual=dist[draw,col]
    if value is None:assert math.isnan(actual),(draw,k,value,actual)
    elif value=='INF':assert actual==math.inf,(draw,k,value,actual)
    else:assert math.isclose(actual,value,abs_tol=2e-10,rel_tol=2e-12),(draw,k,value,actual)
    allcols[col].append(value);checks+=1
   if (draw+1)%250==0:print('independent bootstrap',draw+1,flush=True)
  pts=independent_metrics(rs)
  for k,col in zip(keys,allcols):equal(stats['statistics'][k],dict(point=pts[k],percentile95=[order(col,.025),order(col,.975)],undefined_draws=col.count(None),infinite_draws=col.count('INF'),draws=len(plan)),k)
 save('REBUILD.json',dict(status='PASS',rows=len(rs),summary_scopes=3,bootstrap_draw_values=checks,seconds=time.monotonic()-start,method='Independent grouping, first/risk pooled hazards, inverse beta-tail intervals, order-statistic quantiles, selected corner subsets, paired joins and stored whole-block resample allocation. JSON numerical tolerance2e-10, Markdown exact bytes.'),base)
 return z
if __name__=='__main__':
 base=pathlib.Path(sys.argv[1]);rebuild(rows(base/'rows.jsonl'),base,sys.argv[2:]!=['no_boot'])
