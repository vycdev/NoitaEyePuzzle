"""Task-owned reducers, joins, sealed-state finalizer, renderer, and validators."""
from run759 import *
import numpy as np
from scipy.stats import binom,beta
ARMS=['K0_w2','R_6_3_w2','K0_w1','R_6_3_w2_NULL','K0_w1_NULL','K0_w3','R_6_3_w1','R_6_3_w3']
SCALARS=['S2','E8','R','J','M',*FLOORS]
EVENTS=['joint','CM','CM_E','NOBIN']
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def event(v):return dict(count=int(sum(v)),n=len(v),exact95=interval(sum(v),len(v)))
def describe(v):
 a=sorted(x for x in v if x is not None);n=len(a)
 if not n:return dict(n=0,median=None,median95=[None,None])
 k=int(binom.ppf(.025,n,.5));return dict(n=n,median=statistics.median(a),median95=[a[max(0,k-1)],a[min(n-1,n-k)]],central95=[a[int((n-1)*.025)],a[math.ceil((n-1)*.975)]])
def tail(w,l):return float(binom.sf(w-1,w+l,.5)) if w+l else 1.
def paired(x,y):
 assert len(x)==len(y);c=[0]*4
 for a,b in zip(x,y):c[2*bool(a)+bool(b)]+=1
 return dict(n=len(x),cells_00_01_10_11=c,wins=c[2],losses=c[1],p=tail(c[2],c[1]),reverse_p=tail(c[1],c[2]))
def join(rs,a,b):
 by={(r['trial'],r['id']):r for r in rs};assert len(by)==len(rs)
 ts=sorted({t for t,i in by if i==a}&{t for t,i in by if i==b})
 if b.endswith("_NULL"):assert len(ts)==sum(i==b for t,i in by),"unmatched null trial"
 av=[by[t,a] for t in ts];bv=[by[t,b] for t in ts]
 for x,y in zip(av,bv):
  assert x['stage']==y['stage'] and x['language']==y['language']
  if b.endswith('_NULL'):assert y['parent_hash']==x['packet_hash']
 return av,bv

def tables(rs):
 validate(rs);out={'groups':{},'comparisons':{}}
 for arm in sorted({r['id'] for r in rs}):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==arm and (lang=='all' or r['language']==lang)]
   if not v:continue
   cm=[r for r in v if r['CM']]
   out['groups'][arm+'/'+lang]=dict(n=len(v),scalar={f:describe([r[f] for r in v]) for f in SCALARS},bins=[describe([r['bins'][k] for r in v]) for k in range(5)],event_bins=[describe([r['event_bins'][k] for r in v]) for k in range(5)],events={f:event([r[f] for r in v]) for f in EVENTS},floors={f:event([r['hits'][f] for r in v]) for f in FLOORS},gates={f:event([r['gates'][f] for r in v]) for f in v[0]['gates']},first_failed=dict(collections.Counter(r['first_failed'] for r in v)),class_histogram={str(k):describe([r['class_histogram'].get(str(k),r['class_histogram'].get(k,0)) for r in v]) for k in sorted({int(k) for r in v for k in r['class_histogram']})},CM_overshoot=dict(n=len(cm),any=sum(any(r[f]>t for f,t in [('R',363),('J',111),('M',252)]) for r in cm),coordinates={f:dict(above=sum(r[f]>t for r in cm),equal=sum(r[f]==t for r in cm),below=sum(r[f]<t for r in cm)) for f,t in [('R',363),('J',111),('M',252)]}))
 for a,b in [('R_6_3_w2','K0_w2'),('R_6_3_w2','R_6_3_w2_NULL'),('R_6_3_w2','K0_w1'),('K0_w1','K0_w1_NULL')]:
  for lang in ['all','en','fi']:
   av,bv=join([r for r in rs if lang=='all' or r['language']==lang],a,b)
   if not av:continue
   cells={}
   for x,y in itertools.product([False,True],repeat=2):
    pairs=[(r,s) for r,s in zip(av,bv) if r['gates']['S2_band']==x and s['gates']['S2_band']==y]
    cells[str(int(x))+str(int(y))]=dict(n=len(pairs),CM=paired([r['CM'] for r,s in pairs],[s['CM'] for r,s in pairs]))
   out['comparisons'][a+':'+b+'/'+lang]=dict(events={f:paired([r[f] for r in av],[r[f] for r in bv]) for f in EVENTS},common_S2_band=cells)
 return out

def state():
 b=(D/'CONTROL_LEDGER.json').read_bytes();assert hashlib.sha256(b).hexdigest()==(D/'CONTROL_LEDGER.sha256').read_text().strip();return json.loads(b)
def seal(v):
 save('CONTROL_LEDGER.json',v);(D/'CONTROL_LEDGER.sha256').write_text(hashlib.sha256((D/'CONTROL_LEDGER.json').read_bytes()).hexdigest()+'\n')
def finalizer(z,s=None):
 s=state() if s is None else s
 rep='EDGE_REPLICATES';own='NOT_RUN'
 if not s['controls_done'] or s['logic_repairs']>2:rep='FAILED_CONTROL'
 elif not s['complete']:rep='INCOMPLETE'
 elif s['numeric_fault']:rep='NUMERIC_FAULT'
 elif not s['instrument']:rep='INSTRUMENT_WEAK'
 elif not s['powered']:rep='UNPOWERED'
 else:
  c=z['comparisons'];g=z['groups'];vs=c['R_6_3_w2:K0_w2/all']['events']['CM'];null=c['R_6_3_w2:R_6_3_w2_NULL/all']['events']['CM']
  if vs['p']>=.01:rep='EDGE_FAILS'
  elif null['p']>=.01 or g['R_6_3_w2/all']['events']['CM']['exact95'][1]<.0075:rep='EDGE_SHRINKS'
 if rep in ['EDGE_FAILS','EDGE_SHRINKS','EDGE_REPLICATES'] and 'K0_w1/all' in z['groups']:
  p=z['comparisons']['R_6_3_w2:K0_w1/all']['events']['CM'];g=z['groups'];a=g['K0_w1/all']['events']['CM'];b=g['R_6_3_w2/all']['events']['CM'];n=g.get('K0_w1_NULL/all',{}).get('events',{}).get('CM');null_ok=n is not None and n['count']/n['n']<=a['count']/a['n']
  if p['reverse_p']<.01 and null_ok:own='OWN_DIAL_K0'
  elif p['p']>=.01 and p['reverse_p']>=.01 and a['count']>=b['count']/2 and null_ok:own='OWN_DIAL_EVEN'
  elif p['p']<.01:own='OWN_DIAL_CONTEXT'
  else:own='OWN_DIAL_UNRESOLVED'
 if s['rebuild_differs']:rep+='_REBUILD_DIFFERS'
 return dict(replication=rep,own_dial=own)

def validate_dial(r):
 arm=r["id"][:-5] if r["id"].endswith("_NULL") else r["id"]
 fixed={"K0_w1":1,"K0_w2":2,"K0_w3":3,"R_6_3_w1":1,"R_6_3_w2":2,"R_6_3_w3":3}
 assert arm in fixed and r["w"]==fixed[arm],"dial changed after freeze"
 return True

def validate(rs,stage=None):
 seen=set()
 for r in rs:
  validate_dial(r)
  key=r['trial'],r['id'];assert key not in seen;seen.add(key)
  assert r['role_seal']==digest([r['trial'],r['id'],r['stage'],r['packet_hash']])
  assert stage is None or r['stage']==stage
  assert r['CM']==all(r['gates'].values()) and r['joint']==all(r['hits'].values())
  assert r['CM']==gates(r)['CM'] and r['bins']==[sum(r['lag'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 return True

def renderer(z,labels):
 lines=['Labels: '+labels['replication']+'; '+labels['own_dial'],'','|Cell|n|S2|E8|five bins|R|J|M|joint floors|CM exact 95%|CM_E|NOBIN|','|---|---:|---|---|---|---|---|---|---|---|---:|---:|']
 for arm in ARMS:
  if arm+'/all' not in z['groups']:continue
  g=z['groups'][arm+'/all'];d=g['scalar'];e=g['events']
  fmt=lambda v:str(v['median'])+' '+str(v['median95'])
  lines.append('|'+arm+'|'+str(g['n'])+'|'+fmt(d['S2'])+'|'+fmt(d['E8'])+'|'+', '.join(fmt(v) for v in g['bins'])+'|'+fmt(d['R'])+'|'+fmt(d['J'])+'|'+fmt(d['M'])+'|'+str(e['joint']['count'])+'|'+str(e['CM']['count'])+' '+str(e['CM']['exact95'])+'|'+str(e['CM_E']['count'])+'|'+str(e['NOBIN']['count'])+'|')
 return '\n'.join(lines)+'\n'

def bootstrap(rs,seed=759090000,reps=2000):
 # Whole-trial resampling preserves language, book and available original/null cells.
 by={(r['trial'],r['id']):r for r in rs};ts=sorted({r['trial'] for r in rs});arms=sorted({r['id'] for r in rs});strata=collections.defaultdict(list)
 for t in ts:
  r=next(by[t,a] for a in arms if (t,a) in by);strata[(r['language'],r['book'],tuple(a for a in arms if (t,a) in by))].append(t)
 rng=np.random.default_rng(seed);plans=[(v,rng.integers(len(v),size=(reps,len(v)))) for v in strata.values()];out={};draw_hash=hashlib.sha256()
 for v,ix in plans:draw_hash.update(ix.tobytes())
 for arm in arms:
  selected=[(v,ix) for v,ix in plans if (v[0],arm) in by];cell={}
  for f in SCALARS+EVENTS+['bin'+str(k) for k in range(5)]+['eventbin'+str(k) for k in range(5)]:
   samples=[]
   for v,ix in selected:
    vals=[by[t,arm]['bins'][int(f[3:])] if f.startswith('bin') else by[t,arm]['event_bins'][int(f[8:])] if f.startswith('eventbin') else by[t,arm][f] for t in v]
    samples.append(np.array(vals,dtype=float)[ix])
   arr=np.concatenate(samples,axis=1);stats=np.mean(arr,axis=1) if f in EVENTS else np.nanmedian(arr,axis=1);cell[f]=np.quantile(stats,[.025,.975]).tolist()
  out[arm]=cell
 return dict(reps=reps,seed=seed,strata='language/book/available-cell set; whole paired trials',draw_hash=draw_hash.hexdigest(),intervals=out)
