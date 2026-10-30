"""Serialized measurement, historical decisions, comparator and empty rebuild."""
import collections, hashlib, json, pathlib, shutil, statistics, sys
import recount491 as R
import shared_graph491 as G
FLOORS=G.FLOORS
FIELDS=('S2','E8','lag_counts','Lmax','N4','N8','RF_numerator','RF_denominator','RF','flatness','b','bc','doubles')
def read(p):
 with p.open() as f:return [json.loads(line) for line in f]
def write(p,rows):
 with p.open('w') as f:
  for r in rows:f.write(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def hits(g):
 return {k:g[k]>=v and not(k=='closures' and g['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and g['triangle_failures']) for k,v in FLOORS.items()}
def score(q):
 v=R.measure(q['S'],q['H']); graph=G.structure_count(q['S'],q['H']); graph.pop('hits');graph.pop('joint')
 h=hits(graph); return dict(trial=q['trial'],id=q['id'],language=q['language'],control=q['control'],**v,graph=graph,hits=h,joint=all(h.values()))
def aggregate(rows,n,amended):
 by=collections.defaultdict(list)
 for r in rows:
  assert r['hits']==hits(r['graph']) and r['joint']==all(r['hits'].values())
  by[r['id']].append(r)
 assert set(by)==set(R.ARMS)|{x+'_NULL' for x in R.ARMS}
 trials=None; out={}
 for arm,rs in sorted(by.items()):
  ids={r['trial'] for r in rs};assert len(rs)==len(ids)==n
  if trials is None:trials=ids
  assert ids==trials and collections.Counter(r['language'] for r in rs)=={'en':n//2,'fi':n//2}
  def med(k):
   v=[r[k] for r in rs];return None if None in v else statistics.median(v)
  o={k:med(k) for k in FIELDS if k!='lag_counts'}
  o.update(n=n,joint_count=sum(r['joint'] for r in rs),floor_hits={k:sum(r['hits'][k] for r in rs) for k in FLOORS},doubles=sum(r['doubles'] for r in rs),undefined_E8=sum(r['E8'] is None for r in rs),Lmax_ge13=sum(r['Lmax']>=13 for r in rs),pooled_lag_counts=[sum(r['lag_counts'][i] for r in rs) for i in range(64)],lag_profile=[statistics.median(sum(r['lag_counts'][a:b]) for r in rs) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))])
  out[arm]=o
 baseline=out['K0']['joint_count']
 def partial(x):return x['joint_count']>=baseline and ((x['S2'] is not None and 45<=x['S2']<=95) or (x['E8'] is not None and x['E8']<=.30))
 def full(x):return x['joint_count']>=baseline and x['S2'] is not None and 45<=x['S2']<=95 and x['E8'] is not None and x['E8']<=.30
 for arm in R.ARMS:
  o=out[arm];null=out[arm+'_NULL']; o['partial_criteria']=partial(o);o['full_criteria']=full(o);o['null_partial_criteria']=partial(null);o['null_full_criteria']=full(null)
  kill=partial(null) if amended else full(null)
  o['verdict']='DOUBLES_KILL' if o['doubles'] else 'NULL_REACHES' if kill and o['joint_count']>=1 else 'NONE' if not partial(o) else 'CANDIDATE' if full(o) else 'PARTIAL'
 return out
def equal(a,b):
 if a is None or b is None:return a is None and b is None
 if isinstance(a,bool) or isinstance(b,bool):return a==b
 if isinstance(a,(float,int)) and isinstance(b,(float,int)):return abs(a-b)<=1e-9
 if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
 if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(equal(a[k],b[k]) for k in a)
 return a==b
def compare_rows(rows,producer):
 expected={(r['trial'],r['id']):r for r in rows};seen=set();errors=[]
 for p in producer:
  key=p['trial'],p['id']; assert key in expected and key not in seen;seen.add(key);r=expected[key]
  for k in FIELDS+('hits','joint','language','control'):
   if not equal(r[k],p[k]):errors.append([key,k,r[k],p[k]])
  for k,v in r['graph'].items():
   if not equal(v,p[k]):errors.append([key,k,v,p[k]])
 assert seen==set(expected)
 return errors
def render(out):
 lines=['|Arm|S2|E8|Joint|Six hits|Lmax/N4/N8|RF|b/bc|Lmax≥13|Verdict|','|---|---:|---:|---:|---|---|---:|---|---:|---|']
 for arm,o in sorted(out.items()):
  lines.append('|{}|{}|{}|{}/{}|{}|{}/{}/{}|{}|{}/{}|{}|{}|'.format(arm,o['S2'],o['E8'],o['joint_count'],o['n'],'/'.join(str(o['floor_hits'][k]) for k in FLOORS),o['Lmax'],o['N4'],o['N8'],o['RF'],o['b'],o['bc'],o['Lmax_ge13'],o.get('verdict','control')))
 return '\n'.join(lines)+'\n'
def rebuild(projection,dest):
 dest.mkdir(parents=True,exist_ok=False);rows=[score(q) for q in read(projection)];write(dest/'rows.jsonl',rows)
 for amended in (False,True):
  out=aggregate(rows,32,amended);R.dump(dest/('amended.json' if amended else 'original.json'),out);(dest/('amended.md' if amended else 'original.md')).write_text(render(out))
 return rows
def compare_summary(out,producer):
 errors=[]
 for arm,o in out.items():
  p=producer[arm]
  for k in ('S2','E8','joint_count','floor_hits','doubles','undefined_E8','Lmax','N4','N8','RF','flatness','b','bc','lag_profile','pooled_lag_counts','verdict','partial_criteria','full_criteria','null_full_criteria'):
   if k in o and not equal(o[k],p[k]):errors.append([arm,k,o[k],p[k]])
 return errors

def filtered_scores(path,trials):
 # Filtering the raw JSON text by the trial field happens before deserialization.
 import re
 pat=re.compile(r'"trial"\s*:\s*(\d+)')
 with path.open() as f:
  for line in f:
   m=pat.search(line);assert m
   if int(m.group(1)) in trials:yield json.loads(line)

def seal_files(files):return {str(p):R.digest(p) for p in files}
