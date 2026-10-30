import os
for x in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import json,pathlib,collections,itertools,math
import numpy as np
from scipy.stats import rankdata
D=pathlib.Path(__file__).resolve().parent
with open(D/'generated/own_rows.jsonl') as f: rows=[json.loads(s) for s in f]
roles=['K0','PORTAL41','LATIN_SAFE','R_6_3','K0_INDEPENDENT','K0_NULL','PORTAL41_NULL','LATIN_SAFE_NULL']
ms=['S2','P','extras','passage_support','max_length','source_x2','source_collision','source_distinct','output_x2','output_collision','output_distinct']
ds=['J','S2','P','extras','source_x2','source_collision','source_distinct','output_x2','output_collision','output_distinct']
def rho(a,b):
 if len(a)<2:return None
 x=rankdata(a);y=rankdata(b);x=x-np.mean(x);y=y-np.mean(y);a=float(np.dot(x,x));b=float(np.dot(y,y));return float(np.dot(x,y)/(a*b)**.5) if a*b else None
def centered(rs,m,keys):
 buckets=collections.defaultdict(list)
 for r in rs:
  if r.get(m) is not None and r.get('J') is not None:buckets[tuple(r[k] for k in keys)].append(r)
 x=[];y=[];u=0
 for k in sorted(buckets):
  z=buckets[k]
  if len(z)<2:u+=1;continue
  a=rankdata([q['J'] for q in z]);b=rankdata([q[m] for q in z]);u+=int(len(set(a))==1 or len(set(b))==1);x.extend(a-np.mean(a));y.extend(b-np.mean(b))
 if not x:return None,u
 a=np.asarray(x);b=np.asarray(y);den=(float(a@a)*float(b@b))**.5
 return (float(a@b/den) if den else None),u
def q(v):return [float(z) for z in np.quantile(v,[0,.25,.5,.75,1])] if v else None
by={k:[r for r in rows if r['id']==k] for k in roles};out={}
for k,rs in by.items():
 z={'n':len(rs),'books':dict(collections.Counter(str(r['book']) for r in rs)),'languages':dict(collections.Counter(r['language'] for r in rs)),'associations':{},'distributions':{},'bins':{}}
 for m in ms:
  v=[r for r in rs if r.get(m) is not None];c,u=centered(v,m,['language']);z['associations'][m]=dict(pooled=rho([r['J'] for r in v],[r[m] for r in v]),language_rank_centered=c,undefined_language_strata=u,missing=len(rs)-len(v),constant_J=len(set(r['J'] for r in v))<2,constant_metric=len(set(r[m] for r in v))<2)
 for s in ['all','en','fi']:z['distributions'][s]={m:q([r[m] for r in rs if s=='all' or r['language']==s]) for m in ds}
 for m,spans in [('S2',[(0,44),(45,95),(96,999999)]),('P',[(0,2),(3,17),(18,999999)])]:
  z['bins'][m]=[]
  for lo,hi in spans:
   v=[r['J'] for r in rs if lo<=r[m]<=hi];z['bins'][m].append(dict(range=[lo,hi if hi<999999 else None],n=len(v),J=q(v)))
 out[k]=z
orig=[r for r in rows if r['id'] in roles[:4]]
out['pooled_primary']={m:dict(pooled=rho([r['J'] for r in orig],[r[m] for r in orig]),arm_language_rank_centered=centered(orig,m,['id','language'])[0]) for m in ms}
lookup={(r['id'],r['trial']):r for r in rows};trials=sorted(r['trial'] for r in by['K0']);groups=collections.defaultdict(list)
for t in trials:groups[(lookup['K0',t]['language'],lookup['K0',t]['book'])].append(t)
rng=np.random.default_rng(70820261030);draws=[[int(t) for ts in groups.values() for t in rng.choice(ts,size=len(ts),replace=True)] for _ in range(2000)];out['paired']={}
for a,b in [(k,'K0') for k in roles[1:5]]+[(k,k+'_NULL') for k in ['K0','PORTAL41','LATIN_SAFE']]:
 valid={t for t in trials if (a,t) in lookup and (b,t) in lookup};dif={t:lookup[a,t]['J']-lookup[b,t]['J'] for t in valid}
 if len(valid)<len(trials):
  ng=[sorted(set(ts)&valid) for ts in groups.values()];ng=[x for x in ng if x];nr=np.random.default_rng(70820261031);samples=[[int(t) for ts in ng for t in nr.choice(ts,size=len(ts),replace=True)] for _ in range(2000)]
 else:samples=draws
 v=[float(np.mean([dif[t] for t in ss])) for ss in samples];out['paired'][a+' - '+b]=dict(n=len(valid),mean=float(np.mean(list(dif.values()))),median=float(np.median(list(dif.values()))),mean_bootstrap95=[float(x) for x in np.quantile(v,[.025,.975])])
out['R_6_3_NULL']='NOT_GENERATED'
original=json.load(open(D/'TABLES.json'))
def compare(a,b,path=''):
 if isinstance(a,dict):
  assert set(a)==set(b),path
  for k in a:compare(a[k],b[k],path+'/'+k)
 elif isinstance(a,list):
  assert len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
 elif isinstance(a,float):assert isinstance(b,(int,float)) and math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(path,a,b)
 else:assert a==b,(path,a,b)
compare(out,original)
# Detailed book denominators and all distribution metrics.
books={}
for role,rs in by.items():
 books[role]={}
 for book in sorted({r['book'] for r in rs}):
  v=[r for r in rs if r['book']==book];books[role][str(book)]={'language':v[0]['language'],'n':len(v),'distributions':{m:q([r[m] for r in v]) for m in ds}}
(D/'BOOK_TABLES.json').write_text(json.dumps(books,sort_keys=True,indent=2)+'\n')
(D/'CONSUMER_REBUILD.json').write_text(json.dumps(dict(status='PASS',all_json_tables_rebuilt=True,all_2000_draw_intervals_rebuilt=True,numeric_absolute_and_relative_tolerance=1e-12,source='own_rows.jsonl',book_tables=books),sort_keys=True,indent=2)+'\n')
# Parse every rendered row against this consumer's independently rebuilt values.
sections={};section=None
for line in (D/'TABLES.md').read_text().splitlines():
 if line.startswith('## '):section=line[3:];sections[section]=[]
 elif line.startswith('|') and not line.startswith('|---') and section:sections[section].append(line.strip('|').split('|'))
def fmt(v):
 if v is None:return 'undefined'
 if isinstance(v,list):return ', '.join(fmt(t) for t in v)
 if isinstance(v,float):return format(v,'.6g')
 return str(v)
def row(*values):return [fmt(v) for v in values]
expected=[]
for role in roles:
 for m in ms:
  a=out[role]['associations'][m];expected.append(row(role,m,out[role]['n'],a['pooled'],a['language_rank_centered'],a['undefined_language_strata'],a['missing'],a['constant_metric']))
assert sections['Correlations'][1:]==expected
expected=[row(m,a['pooled'],a['arm_language_rank_centered']) for m,a in sorted(out['pooled_primary'].items())];assert sections['Four primary originals pooled and arm/language centered'][1:]==expected
expected=[]
for role in roles:
 for scope in ['all','en','fi']:
  n=out[role]['n'] if scope=='all' else out[role]['languages'][scope]
  for m in ds:expected.append(row(role,scope,n,m,out[role]['distributions'][scope][m]))
assert sections['Distributions by arm and language'][1:]==expected
expected=[]
for role in roles:
 for book,z in sorted(books[role].items(),key=lambda kv:int(kv[0])):
  for m in ds:expected.append(row(role,book,z['language'],z['n'],m,z['distributions'][m]))
assert sections['Distributions by book'][1:]==expected
expected=[]
for role in roles:
 for m in ['S2','P']:
  for z in out[role]['bins'][m]:expected.append(row(role,m,z['range'],z['n'],z['J']))
assert sections['S2 and passage-count strata'][1:]==expected
expected=[row(k,a['n'],a['mean'],a['median'],a['mean_bootstrap95']) for k,a in sorted(out['paired'].items())];assert sections['Paired J differences'][1:]==expected
receipt=json.load(open(D/'CONSUMER_REBUILD.json'));receipt['all_markdown_rows_and_order_rebuilt']=True;receipt['markdown_sections']={k:len(v)-1 for k,v in sections.items()};(D/'CONSUMER_REBUILD.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
