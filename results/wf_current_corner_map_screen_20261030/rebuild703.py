"""Separate serialized-row report rebuild: no imports from report703."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import collections,statistics,math,random
from scipy.stats import beta

def fraction(a,b):return a/b if b else ('INF' if a else None)
def ci(k,n):return None if not n else [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def build(rows,A,draws=2000):
 expected=[]
 for t in A['main']:
  expected.extend((t,x) for x in (('WF11','WF11_NULL','K0','K0_NULL') if t in A['null_subset'] else ('WF11','K0')))
 assert [(r['trial'],r['id']) for r in rows]==expected
 summary={};names=('joint','corner','Q','E','run13','mask_exact')
 for arm in ('WF11','K0','WF11_NULL','K0_NULL'):
  for lang in ('all','en','fi'):
   pool=[x for x in rows if x['id']==arm and (lang=='all' or x['language']==lang)]
   for scope in ('all','own_corner'):
    sub=pool if scope=='all' else [x for x in pool if x['status']=='ok' and x['corner']]
    total=len(sub);good=[x for x in sub if x['status']=='ok'];n=len(good);d={'allocated':total,'observed':n,'capped':total-n}
    for name in names:
     k=len([x for x in good if x[name]]);d[name]={'count':k,'attempts':total,'observed':n,'completion_bounds':[k/total,(k+total-n)/total] if total else None,'exact95_observed':ci(k,n)}
    for name in ('S2','E8','R','J','M'):
     vals=[x[name] for x in good if x[name] is not None];d[name]={'median':statistics.median(vals) if vals else None,'undefined':n-len(vals)}
    c=collections.Counter(str(t) for x in good for t in x['passage_lengths']);d['passage_lengths']=dict(sorted(c.items(),key=lambda x:int(x[0])))
    for src,dest in (('first','first'),('risk','risk'),('lag','lag'),('opportunities','opportunities')):d[dest]=[sum(x[src][j] for x in good) for j in range(64)]
    if good:
     a=fraction(sum(d['first'][:4]),sum(d['risk'][:4]));b=fraction(sum(d['first'][4:8]),sum(d['risk'][4:8]));d['H']=fraction(b,a) if isinstance(a,(int,float)) and isinstance(b,(int,float)) else None
     d['occupancy']=[fraction(sum(d['lag'][i:j]),sum(d['opportunities'][i:j])) for i,j in ((0,4),(4,8),(8,16),(16,32),(32,64))]
    else:d['H']=None;d['occupancy']=[None]*5
    summary[arm+'/'+lang+'/'+scope]=d
 groups={}
 for r in rows:groups.setdefault(r['trial'],{})[r['id']]=r
 strata=collections.defaultdict(list)
 for t,g in groups.items():
  b=g['WF11']['book'];book=str(b.get('id',b.get('path',b))) if isinstance(b,dict) else str(b)
  key=(g['WF11']['language'],book,'WF11_NULL' in g,tuple(g[k]['status'] for k in ('WF11_NULL','K0_NULL') if k in g));strata[key].append(g)
 fields=('joint','corner','Q','E','run13','mask_exact','S2','E8','R','J','M')+tuple('corner_'+x for x in ('S2','E8','R','J','M'))+('H','corner_H')
 def delta(gs,k):
  gs=list(gs)
  if k in ('H','corner_H') or k.startswith('corner_'):
   corner=k.startswith('corner_');field=k[7:] if corner else k
   def value(arm):
    rr=[x[arm] for x in gs if x[arm]['status']=='ok' and (not corner or x[arm]['corner'])]
    if field=='H':
     a=fraction(sum(sum(x['first'][:4]) for x in rr),sum(sum(x['risk'][:4]) for x in rr));b=fraction(sum(sum(x['first'][4:8]) for x in rr),sum(sum(x['risk'][4:8]) for x in rr))
     return fraction(b,a) if isinstance(a,(int,float)) and isinstance(b,(int,float)) else None
    v=[x[field] for x in rr if x[field] is not None];return sum(v)/len(v) if v else None
   a,b=value('WF11'),value('K0');return a-b if isinstance(a,(int,float)) and isinstance(b,(int,float)) else None
  v=[]
  for x in gs:
   a,b=x['WF11'],x['K0']
   if a['status']=='ok' and b['status']=='ok' and a.get(k) is not None and b.get(k) is not None:v.append(float(a[k])-float(b[k]))
  return sum(v)/len(v) if v else None
 def null_delta(gs,arm,k):
  vals=[]
  for x in gs:
   if arm+'_NULL' in x and x[arm]['status']=='ok' and x[arm+'_NULL']['status']=='ok' and x[arm][k] is not None and x[arm+'_NULL'][k] is not None:vals.append(float(x[arm][k])-float(x[arm+'_NULL'][k]))
  return sum(vals)/len(vals) if vals else None
 keys=[(a,k) for a in ('WF11','K0') for k in ('joint','corner','Q','E','run13','mask_exact','S2','E8','R','J','M')];nullpoint={key:null_delta(groups.values(),*key) for key in keys};nulldraw={key:[] for key in keys};nullmissing=dict.fromkeys(keys,0)
 point={k:delta(groups.values(),k) for k in fields};draw={k:[] for k in fields};missing=dict.fromkeys(fields,0);rng=random.Random(703050000)
 for _ in range(draws):
  chosen=[]
  for group in strata.values():
   for _ in group:chosen.append(group[rng.randrange(len(group))])
  for key in keys:
   x=null_delta(chosen,*key)
   if x is None:nullmissing[key]+=1
   else:nulldraw[key].append(x)
  for k in fields:
   x=delta(chosen,k)
   if x is None:missing[k]+=1
   else:draw[k].append(x)
 contrasts={}
 for k,v in draw.items():
  v.sort();interval=[v[math.floor((len(v)-1)*p)] if v else None for p in (.025,.975)]
  contrasts[k]={'point':point[k],'bootstrap95':interval,'undefined_draws':missing[k],'draws':draws}
 null_contrasts={}
 for (a,k),v in nulldraw.items():
  v.sort();null_contrasts[a+'/'+k]={'point':nullpoint[a,k],'bootstrap95':[v[math.floor((len(v)-1)*p)] if v else None for p in (.025,.975)],'undefined_draws':nullmissing[a,k],'draws':draws,'allocated_pairs':len(A['null_subset']),'observed_pairs':sum(a+'_NULL' in x and x[a+'_NULL']['status']=='ok' for x in groups.values())}
 return {'summaries':summary,'contrasts':contrasts,'own_null_contrasts':null_contrasts,'bootstrap_seed':703050000,'strata':{str(k):len(v) for k,v in strata.items()}}
def markdown(z):
 s='|Arm|n observed / allocated|Joint|Corner|Q|E|13-run|49-bit mask|\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
 for a in ('WF11','K0','WF11_NULL','K0_NULL'):
  x=z['summaries'][a+'/all/all'];s+='|'+a+'|'+str(x['observed'])+'/'+str(x['allocated'])+'|'
  s+='|'.join(str(x[k]['count'])+'/'+str(x['allocated']) for k in ('joint','corner','Q','E','run13','mask_exact'))+'|\n'
 return s
