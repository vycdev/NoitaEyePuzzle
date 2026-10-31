"""Step752 owned orchestration; inherited scientific implementation is unedited."""
import os,sys,pathlib
sys.dont_write_bytecode=True
ROOT=pathlib.Path(__file__).resolve().parents[2]; P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; O=ROOT/'results/eye_return_ties_20261030'; PY='/Users/vycdev/eyeloop/venv/bin/python'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.path.insert(0,str(O))
import common750 as C, source750 as S, analysis750 as A, geometry750 as Geo
from common750 import L,OPEN,OFF,NAMES,MAIN,FLOORS,fork,UF,graph,edges,shape,cp,exact,paired,delta,balanced,objsha,sha,load,stream,qs
import json,datetime,time,hashlib,collections,statistics,math,itertools,subprocess,random,copy
import numpy as np
from physical747 import verify,null_verify
START=datetime.datetime.fromisoformat('2026-10-31T00:32:21.231406+00:00'); DEADLINE=START.timestamp()+12600;RESEARCH_END=DEADLINE-1500
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),remaining=DEADLINE-now.timestamp())
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 print(json.dumps(r),flush=True)
 assert now.timestamp()<(DEADLINE if delivery else RESEARCH_END),'delivery reserve reached'
 return r
LABELS=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','UNPOWERED','NEITHER_REACHES','K0_FAVOURED','CONTEXT_FAVOURED','NULL_REACHES','BOTH_REACH','MIXED']
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]; ES=Geo.ES
GATE_ORDER=list(FLOORS)+['no_doubles','S2_band','bin1','bin2','R_band','J_band']
def gates(r):
 z={f:r[f]>=v and (f!='closures' or r['closure_status']!='UNKNOWN') and (f!='triangle_agreements' or not r['triangle_failures']) for f,v in FLOORS.items()}
 z.update(no_doubles=r['doubles']==0,S2_band=45<=r['S2']<=95,bin1=sum(r['lag'][:4])<=6,bin2=sum(r['lag'][4:8])>=8,R_band=327<=r['R']<=399,J_band=100<=r['J']<=122)
 return z

def decision(state,d):
 if not state['controls_pass'] or state['logic_repairs']>2 or state['no_value_repairs']>2 or state['formatting_repairs']>3:return 'FAILED_CONTROL'
 if not state['complete']:return 'INCOMPLETE'
 if not state['instrument_pass']:return 'INSTRUMENT_WEAK'
 if not state['powered']:return 'UNPOWERED'
 arms=list(d);ctx=[m for m in arms if m!='K0']
 if all(d[m]['upper']<.01 for m in arms):return 'NEITHER_REACHES'
 if ctx and all(d['K0']['vs_'+m]<.01 for m in ctx) and d['K0']['vs_null']<.01:return 'K0_FAVOURED'
 if any(d[m]['vs_K0']<.01 and d[m]['vs_null']<.01 for m in ctx):return 'CONTEXT_FAVOURED'
 lead=max(arms,key=lambda m:d[m]['rate'])
 if d[lead]['count'] and d[lead]['null_count'] and d[lead]['vs_null']>=.01:return 'NULL_REACHES'
 if d['K0']['lower']>=.01 and any(d[m]['lower']>=.01 and min(d[m]['vs_K0'],d['K0']['vs_'+m])>=.01 for m in ctx):return 'BOTH_REACH'
 return 'MIXED'
def sealed_state(path=P/'CONTROL_LEDGER.json'):
 x=load(path);seal=load(path.with_name('CONTROL_STATE_SEAL.json'));assert sha(path)==seal['ledger_sha256'];assert x['repairs']==load(P/'REPAIRS.json')
 assert all(v['status']=='DONE' for v in x['items'].values())
 r=x['repairs'];return dict(controls_pass=x['controls_pass'],complete=x['complete'],instrument_pass=x['instrument_pass'],powered=x['powered'],logic_repairs=len(r['wrong_value_logic']),no_value_repairs=len(r['postblock_no_value']),formatting_repairs=len(r['formatting']))
def seal(**changes):
 x=load(P/'CONTROL_LEDGER.json');x.update(changes);x['repairs']=load(P/'REPAIRS.json');save('CONTROL_LEDGER.json',x);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(P/'CONTROL_LEDGER.json')))
def reduce_flags(rows,arms=MAIN):
 d={}
 for m in arms:
  a=[r for r in rows if r['id']==m];n=[r for r in rows if r['id']==m+'_NULL'];assert a
  k=sum(r['CM'] for r in a);ci=cp(k,len(a));d[m]=dict(count=k,n=len(a),rate=k/len(a),lower=ci[0],upper=ci[1],null_count=sum(r['CM'] for r in n),null_n=len(n),vs_null=paired(a,n)['p'] if n else 1.)
  for b in arms:
   if b!=m:d[m]['vs_'+b]=paired(a,[r for r in rows if r['id']==b])['p']
 return d

def validate_rows(rows,expected=None,fixture=False):
 seen=set();sources={}
 for r in rows:
  k=(r['trial'],r['id']);assert k not in seen;seen.add(k)
  if not fixture:assert r['trial']>=752000000,'exposed blocks forbidden in new cohorts'
  assert r['id'].endswith(r['machine']+('_NULL' if r['control'] else ''))
  assert r['w']==2 or r['stage']=='placement'
  v=A.derive(r)
  for f in ('CM','C5','joint','S2','E8','R','J','M'):assert r[f]==v[f]
  assert r['CM']==all(gates(r).values())
  assert sum(r['pair_returns'])==r['S2'] and r['s']==len(r['sites'])
  kk=(r['trial'],r['placement'],r['w']);assert kk not in sources or sources[kk]==r['source_hash'];sources[kk]=r['source_hash']
 if expected is not None:assert seen==set(map(tuple,expected)),(len(seen),len(expected))
 return dict(status='PASS',rows=len(rows))
def finalizer(rows,state=None,arms=MAIN,expected=None,fixture=False):
 validation=validate_rows(rows,expected,fixture);state=sealed_state() if state is None else state;d=reduce_flags(rows,arms)
 return dict(label=decision(state,d),state=state,tests=d,validation=validation)
def renderer(z):
 return z['label']+'\n'+'\n'.join(f"{m}: {r['count']}/{r['n']} [{r['lower']:.8g}, {r['upper']:.8g}]; own-null {r['null_count']}/{r['null_n']}; p={r['vs_null']:.8g}" for m,r in z['tests'].items())+'\n'
def boot(vals,tags,mean=False):
 a=np.array(vals,float);rng=np.random.default_rng(752090000);groups={}
 for i,t in enumerate(tags):groups.setdefault(tuple(t),[]).append(i)
 plan=np.concatenate([rng.choice(g,(2000,len(g)),replace=True) for g in groups.values()],axis=1)
 f=np.nanmean if mean else np.nanmedian;y=f(a[plan],axis=1)
 return dict(median=float(f(a)),whole_block95=np.quantile(y,[.025,.975]).tolist())
def stats(rows):
 out={}
 for arm in dict.fromkeys(r['id'] for r in rows):
  for lang in ('all','en','fi'):
   v=sorted([r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)],key=lambda r:r['trial'])
   if not v:continue
   tags=[(r['language'],r['book']['book']) for r in v];z=dict(n=len(v))
   for f in ('S2','E8','R','J','M','share_E1W1','share_E4E5','realized_s'):
    vals=[r[f] if r[f] is not None else np.nan for r in v];z[f]=boot(vals,tags)
   z['bins']=[boot([sum(r['lag'][a-1:b]) for r in v],tags) for a,b in BINS]
   z['mean_class']=boot([r['R']/r['J'] if r['J'] else np.nan for r in v],tags);z['classes_above5']=boot([sum(s>5 for s in r['component_sizes']) for r in v],tags)
   z['floors']={f:dict(values=boot([r[f] for r in v],tags),count=sum(gates(r)[f] for r in v),exact95=cp(sum(gates(r)[f] for r in v),len(v))) for f in FLOORS}
   for f in ('joint','CM','C5','overshoot_T','mask_exact'):
    k=sum(r[f] for r in v);z[f]=dict(count=k,n=len(v),rate=k/len(v),exact95=cp(k,len(v)))
   z['three_bin_condition']=sum(sum(r['lag'][:4])<=6 and sum(r['lag'][4:8])>=8 and sum(r['lag'][16:32])>=28 for r in v)
   z['runs13']=dict(blocks=sum(r['runs13']>0 for r in v),runs=sum(r['runs13'] for r in v));z['first_failed']=dict(collections.Counter(next((f for f,b in gates(r).items() if not b),'PASS') for r in v));z['one_gate_short']=dict(collections.Counter(next(f for f,b in gates(r).items() if not b) for r in v if sum(not b for b in gates(r).values())==1));out[arm+'/'+lang]=z
 return out

def run(stage,jobs,cap):
 clock(stage+'_before');t0=time.monotonic();dest=G/stage;dest.mkdir(exist_ok=False);save('jobs.json',jobs,dest)
 last_source_key=None;last_source=None
 with (dest/'sources.jsonl').open('w') as f:
  for q in jobs:
   if q.get('plan'):
    plan=q['plan'];S.PLANS.append(plan)
   source_key=(q['trial'],q['w'],q['placement'])
   b=last_source if source_key==last_source_key else S.generate(q['trial'],q['w'],q['placement']);last_source_key=source_key;last_source=b
   if q.get('plan'):S.PLANS.pop()
   f.write(json.dumps(dict(**q,source=b),separators=(',',':'))+'\n')
 elapsed=time.monotonic()-t0;deadline=min(time.time()+cap-elapsed,RESEARCH_END)
 with (dest/'worker.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker750.cjs'),str(dest/'sources.jsonl'),str(dest/'packets.jsonl'),str(deadline)],check=True,stdout=log,stderr=log,timeout=max(1,deadline-time.time()))
 rows=[];parents={};last=None;chars=nullchars=0;expected=[]
 for q in jobs:
  for m in q['machines']:
   expected.append([q['trial'],q['cell_prefix']+m])
   if q['null']:expected.append([q['trial'],q['cell_prefix']+m+'_NULL'])
 with (dest/'rows.jsonl').open('w') as f:
  for p in stream(dest/'packets.jsonl'):
   if p['trial']!=last:parents={};last=p['trial']
   if p['control']:nullchars+=null_verify(p,parents[p['parent_id']])
   else:chars+=verify(p);parents[p['id']]=p
   r=A.score(p);r['cm_gate_audit']=gates(r);rows.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
 validate_rows(rows,expected);save('expected.json',expected,dest)
 meta=dict(status='PASS',jobs=len(jobs),rows=len(rows),seconds=time.monotonic()-t0,physical_chars=chars,null_channel_chars=nullchars,packets_sha256=sha(dest/'packets.jsonl'),rows_sha256=sha(dest/'rows.jsonl'))
 save(stage.upper()+'_CHECKPOINT.json',meta);clock(stage+'_checkpoint');return rows,meta

def jobs(n,base,stage='main',arms=MAIN,null_n=None):
 null_n=null_n or {m:0 for m in arms};out=[]
 for i,t in enumerate(balanced(base,n)):
  # Separate machine groups allow different own-null allocations, preserving trial pairing.
  for m in arms:out.append(dict(trial=t,stage=stage,w=2,placement='SITES',machines=[m],null=i<null_n[m],cell_prefix=''))
 return out
