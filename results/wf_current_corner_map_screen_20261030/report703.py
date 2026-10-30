"""Canonical serial whole-block report; no producer scoring imports."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,collections,math,statistics,random,pathlib
from scipy.stats import beta
from counters703 import graph,returns,mask,MASK,floors,qualify
D=pathlib.Path(__file__).resolve().parent

def cp(k,n):
 if not n:return None
 return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def ratio(a,b):return a/b if b else ('INF' if a else None)
def score(p):
 S,H=p['S'],p['H'];assert tuple(map(len,S))==(98,102,117,101,136,123,118,119,113)
 g=graph(H);assert g==graph(H,'bfs');r=returns(S);assert r==returns(S,1);f=floors(S,H);v=qualify(f,r,g);assert not v['E'] or (v['Q'] and v['corner'])
 return dict(trial=p['trial'],id=p['id'],language=p['language'],book=p['book'],status='ok',**g,**f,**v,lag=r['hits'],opportunities=r['opportunities'],first=r['first'],risk=r['risk'],runs=r['runs'],run13=bool(r['runs']),mask49=mask(S),mask_exact=mask(S)==MASK,passage_lengths=[x['length'] for x in H])
def bookid(r):
 b=r['book'];return str(b.get('id',b.get('path',b))) if isinstance(b,dict) else str(b)
def validate(rows,allocation):
 expected={(t,arm) for t in allocation['main'] for arm in ('WF11','K0')}
 expected|={(t,arm+'_NULL') for t in allocation['null_subset'] for arm in ('WF11','K0')}
 keys=[(r['trial'],r['id']) for r in rows];assert len(keys)==len(set(keys)) and set(keys)==expected
 ordered=[(t,role) for t in allocation['main'] for role in (('WF11','WF11_NULL','K0','K0_NULL') if t in set(allocation['null_subset']) else ('WF11','K0'))]
 assert keys==ordered, 'trial/role order mismatch'
 for r in rows:
  assert r['id'] in ('WF11','K0','WF11_NULL','K0_NULL') and r['language']==('en' if r['trial']%9<3 else 'fi')
  if r['status']=='ok':assert r['M']==r['R']-r['J'] and (not r['E'] or r['Q'] and r['corner']) and (not r['corner'] or r['joint'])
def summary(v,allocated):
 good=[r for r in v if r['status']=='ok']; n=len(good); result={'allocated':allocated,'observed':n,'capped':allocated-n}
 for k in ('joint','corner','Q','E','run13','mask_exact'):
  t=sum(bool(x[k]) for x in good);result[k]={'count':t,'attempts':allocated,'observed':n,'completion_bounds':[t/allocated,(t+allocated-n)/allocated] if allocated else None,'exact95_observed':cp(t,n)}
 for k in ('S2','E8','R','J','M'):
  xs=[r[k] for r in good if r[k] is not None];result[k]={'median':statistics.median(xs) if xs else None,'undefined':n-len(xs)}
 result['passage_lengths']=dict(sorted(collections.Counter(str(z) for r in good for z in r['passage_lengths']).items(),key=lambda x:int(x[0])))
 if good:
  f=[sum(r['first'][i] for r in good) for i in range(64)]; risk=[sum(r['risk'][i] for r in good) for i in range(64)];hits=[sum(r['lag'][i] for r in good) for i in range(64)];opp=[sum(r['opportunities'][i] for r in good) for i in range(64)]
  e=ratio(sum(f[:4]),sum(risk[:4]));l=ratio(sum(f[4:8]),sum(risk[4:8]));result['H']=ratio(l,e) if isinstance(e,(float,int)) and isinstance(l,(float,int)) else None
  result.update(first=f,risk=risk,lag=hits,opportunities=opp,occupancy=[ratio(sum(hits[a:b]),sum(opp[a:b])) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))])
 else:result.update(H=None,first=[0]*64,risk=[0]*64,lag=[0]*64,opportunities=[0]*64,occupancy=[None]*5)
 return result

def tables(rows,allocation,bootstrap=2000):
 validate(rows,allocation);out={}
 for arm in ('WF11','K0','WF11_NULL','K0_NULL'):
  for lang in ('all','en','fi'):
   r=[x for x in rows if x['id']==arm and (lang=='all' or x['language']==lang)]
   for scope in ('all','own_corner'):
    q=r if scope=='all' else [x for x in r if x['status']=='ok' and x['corner']]
    # Corner denominator is observed corner population; cap bounds apply to all only.
    out[f'{arm}/{lang}/{scope}']=summary(q,len(r) if scope=='all' else len(q))
 groups=collections.defaultdict(dict)
 for r in rows:groups[r['trial']][r['id']]=r
 # The 256 null-subset blocks form separate availability strata; all roles move together.
 strata=collections.defaultdict(list)
 for t,d in groups.items():
  a=d['WF11'];strata[(a['language'],bookid(a),'WF11_NULL' in d,tuple(d[k]['status'] for k in ('WF11_NULL','K0_NULL') if k in d))].append(d)
 rng=random.Random(703050000);null_samples={(a,k):[] for a in ('WF11','K0') for k in ('joint','corner','Q','E','run13','mask_exact','S2','E8','R','J','M')};null_missing={k:0 for k in null_samples}; metrics=('joint','corner','Q','E','run13','mask_exact','S2','E8','R','J','M')
 metrics=metrics+tuple('corner_'+k for k in ('S2','E8','R','J','M'))+('H','corner_H')
 samples={k:[] for k in metrics};undefined={k:0 for k in metrics}
 def contrast(ds,k):
  if k in ('H','corner_H') or k.startswith('corner_'):
   corner=k.startswith('corner_');field=k[7:] if corner else k
   def armvalue(arm):
    rr=[x[arm] for x in ds if x[arm]['status']=='ok' and (not corner or x[arm]['corner'])]
    if field=='H':
     a=ratio(sum(sum(x['first'][:4]) for x in rr),sum(sum(x['risk'][:4]) for x in rr));b=ratio(sum(sum(x['first'][4:8]) for x in rr),sum(sum(x['risk'][4:8]) for x in rr))
     return ratio(b,a) if isinstance(a,(int,float)) and isinstance(b,(int,float)) else None
    v=[x[field] for x in rr if x[field] is not None];return sum(v)/len(v) if v else None
   a,b=armvalue('WF11'),armvalue('K0');return a-b if isinstance(a,(int,float)) and isinstance(b,(int,float)) else None
  pairs=[(x['WF11'].get(k),x['K0'].get(k)) for x in ds if x['WF11']['status']=='ok' and x['K0']['status']=='ok']
  vals=[float(a)-float(b) for a,b in pairs if a is not None and b is not None]
  return sum(vals)/len(vals) if vals else None
 def null_delta(ds,arm,k):
  vals=[float(x[arm][k])-float(x[arm+'_NULL'][k]) for x in ds if arm+'_NULL' in x and x[arm]['status']=='ok' and x[arm+'_NULL']['status']=='ok' and x[arm][k] is not None and x[arm+'_NULL'][k] is not None]
  return sum(vals)/len(vals) if vals else None
 base=list(groups.values());null_point={key:null_delta(base,*key) for key in null_samples};point={k:contrast(base,k) for k in metrics}
 for _ in range(bootstrap):
  ds=[arr[rng.randrange(len(arr))] for arr in strata.values() for _ in arr]
  for key in null_samples:
   v=null_delta(ds,*key)
   if v is None:null_missing[key]+=1
   else:null_samples[key].append(v)
  for k in metrics:
   v=contrast(ds,k)
   if v is None:undefined[k]+=1
   else:samples[k].append(v)
 def quant(v,p):
  v=sorted(v);return v[min(len(v)-1,math.floor((len(v)-1)*p))] if v else None
 contrasts={k:{'point':point[k],'bootstrap95':[quant(v,.025),quant(v,.975)],'undefined_draws':undefined[k],'draws':bootstrap} for k,v in samples.items()}
 null_contrasts={a+'/'+k:{'point':null_point[a,k],'bootstrap95':[quant(v,.025),quant(v,.975)],'undefined_draws':null_missing[a,k],'draws':bootstrap,'allocated_pairs':len(allocation['null_subset']),'observed_pairs':sum(a+'_NULL' in x and x[a+'_NULL']['status']=='ok' for x in base)} for (a,k),v in null_samples.items()}
 return {'summaries':out,'contrasts':contrasts,'own_null_contrasts':null_contrasts,'bootstrap_seed':703050000,'strata':{str(k):len(v) for k,v in strata.items()}}

def render(z):
 lines=['|Arm|n observed / allocated|Joint|Corner|Q|E|13-run|49-bit mask|','|---|---:|---:|---:|---:|---:|---:|---:|']
 for arm in ('WF11','K0','WF11_NULL','K0_NULL'):
  r=z['summaries'][arm+'/all/all']; lines.append('|'+arm+'|'+f"{r['observed']}/{r['allocated']}"+'|'+'|'.join(f"{r[k]['count']}/{r['allocated']}" for k in ('joint','corner','Q','E','run13','mask_exact'))+'|')
 return '\n'.join(lines)+'\n'
