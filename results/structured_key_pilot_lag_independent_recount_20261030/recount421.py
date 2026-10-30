#!/usr/bin/env python3
"""Step 421 independent observed-LCP recount. Single-process, deterministic."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import csv, hashlib, itertools, json, math, pathlib, random, statistics, sys, time
import numpy as np
D=pathlib.Path(__file__).resolve().parent
G=D/'generated'
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon24_structured_key_late_returns_20261030')
ARMS=['K0','AP10','SA10','PC9','IR9','OR10','ER82']
TRIALS=[406100000,406100001,406100007,406100002,406100008,406100003,406100009,406100004]
LANG={406100000:'en',406100007:'en',406100008:'en',406100009:'en',406100001:'fi',406100002:'fi',406100003:'fi',406100004:'fi'}
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def validate_records(records, trials=TRIALS):
 expected={(a+s,t) for a in ARMS for s in ('','_NULL') for t in trials}
 seen=set()
 for r in records:
  assert set(r)=={'id','trial','language','parent','S'}
  key=(r['id'],r['trial']); assert key in expected and key not in seen, key;seen.add(key)
  assert r['language']==LANG[r['trial']]
  assert r['parent']==(r['id'][:-5] if r['id'].endswith('_NULL') else None)
  assert isinstance(r['S'],list) and len(r['S'])>=2 and all(isinstance(x,list) for x in r['S'])
 assert seen==expected, sorted(expected-seen)
def export():
 pins=json.loads((D/'INPUT_FREEZE.json').read_text())['pins']
 for n in ['PROTOCOL.json','PILOT_PROTOCOL.json','GENERATED_MANIFEST.json','PILOT_CLOSED_SEAL.json','generated/pilot_packets.jsonl']:
  assert sha(SRC/n)==pins[n]['sha256'] and (SRC/n).stat().st_size==pins[n]['bytes']
 rows=[]
 for line in (SRC/'generated/pilot_packets.jsonl').open():
  r=json.loads(line); a=r['id']; rows.append({'id':a,'trial':r['trial'],'language':r['language'],'parent':a[:-5] if a.endswith('_NULL') else None,'S':r['S']})
 validate_records(rows); G.mkdir(exist_ok=True)
 (G/'input_export.jsonl').write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rows))
 return rows
def pair_nested(a,b):
 n=min(len(a),len(b)); d=0
 while d<n and a[d]==b[d]:d+=1
 reason='zero_prefix' if d==0 else ('identical' if len(a)==len(b) and d==n else 'prefix_only' if d==n else 'eligible')
 hits=[0]*64; opp=[0]*64
 if reason=='eligible':
  for lag in range(1,65):
   i=d+lag
   if i<n: opp[lag-1]=1; hits[lag-1]=int(a[i]==b[i])
 return {'d':d,'reason':reason,'hits':hits,'opp':opp}
def pair_vector(a,b):
 n=min(len(a),len(b)); aa=np.asarray(a[:n]);bb=np.asarray(b[:n]); eq=aa==bb
 bad=np.flatnonzero(~eq);d=int(bad[0]) if len(bad) else n
 reason='zero_prefix' if d==0 else ('identical' if len(a)==len(b) and d==n else 'prefix_only' if d==n else 'eligible')
 h=np.zeros(64,dtype=int);o=np.zeros(64,dtype=int)
 if reason=='eligible':
  ix=d+np.arange(1,65);mask=ix<n;o[mask]=1;h[mask]=eq[ix[mask]]
 return {'d':d,'reason':reason,'hits':h.tolist(),'opp':o.tolist()}
def measure(r,fn=pair_nested):
 pairs=[]
 for i,j in itertools.combinations(range(len(r['S'])),2):
  p=fn(r['S'][i],r['S'][j]);pairs.append({'i':i,'j':j,**p})
 h=[sum(p['hits'][k] for p in pairs) for k in range(64)];o=[sum(p['opp'][k] for p in pairs) for k in range(64)]
 s=sum(h[:32]);return {'id':r['id'],'trial':r['trial'],'language':r['language'],'parent':r['parent'],'pairs':pairs,'hits':h,'opp':o,'S2':s,'E8':sum(h[:8])/s if s else None,'bins_hits':[sum(h[a-1:b]) for a,b in BINS],'bins_opp':[sum(o[a-1:b]) for a,b in BINS]}
def keyed(rows,trials=TRIALS):
 keys={(r['id'],r['trial']) for r in rows}; expected={(a+s,t) for a in ARMS for s in ('','_NULL') for t in trials};assert len(rows)==len(keys) and keys==expected
 return {(r['id'],r['trial']):r for r in rows}
def summarize(rows,trials=TRIALS,draws=2000):
 k=keyed(rows,trials); strata=[[t for t in trials if LANG[t]==l] for l in ('en','fi')]; assert all(strata)
 rng=random.Random(421200000); selections=[[rng.choice(s) for s in strata for _ in s] for _ in range(draws)]
 result={}
 for a in ARMS:
  orig=[k[a,t] for t in trials]; null=[k[a+'_NULL',t] for t in trials]
  def val(r,field):
   if field=='early':return sum(r['hits'][:8])
   if field=='late':return sum(r['hits'][8:32])
   return r[field]
  fields={}
  for f in ('early','late','S2','E8'):
   diff={t:(val(k[a,t],f)-val(k[a+'_NULL',t],f) if val(k[a,t],f) is not None and val(k[a+'_NULL',t],f) is not None else None) for t in trials}
   valid=[x for x in diff.values() if x is not None]; boot=[]
   for sel in selections:
    v=[diff[t] for t in sel if diff[t] is not None]
    if v: boot.append(sum(v)/len(v))
   fields[f]={'differences':[diff[t] for t in trials],'mean':sum(valid)/len(valid) if valid else None,'n_valid':len(valid),'missing':len(trials)-len(valid),'percentile95':np.percentile(boot,[2.5,97.5]).tolist() if boot else None,'resamples_valid':len(boot)}
  def agg(rs):
   ev=[r['E8'] for r in rs if r['E8'] is not None];s=[r['S2'] for r in rs];early=[sum(r['hits'][:8]) for r in rs]
   return {'hits':[sum(r['bins_hits'][i] for r in rs) for i in range(5)],'opp':[sum(r['bins_opp'][i] for r in rs) for i in range(5)],'median_S2':statistics.median(s),'median_E8':statistics.median(ev) if ev else None,'pooled_ratio':sum(early)/sum(s) if sum(s) else None,'ratio_of_medians':statistics.median(early)/statistics.median(s) if statistics.median(s) else None,'n_E8':len(ev),'missing_E8':len(rs)-len(ev)}
  result[a]={'original':agg(orig),'null':agg(null),'paired':fields}
 return {'arms':result,'selections':selections,'seed':421200000,'draws':draws,'trials':trials}
def compare_fields(actual, other, fields):
 # None is data, missing key is unavailable. Arrays are compared cell by cell.
 out={'compared':0,'unavailable':[],'discrepancies':[]}
 for f in fields:
  if f not in other: out['unavailable'].append(f); continue
  a=actual[f]; b=other[f]
  av=a if isinstance(a,list) else [a]; bv=b if isinstance(b,list) else [b]
  if len(av)!=len(bv): out['discrepancies'].append({'field':f,'reason':'length','ours':len(av),'theirs':len(bv)});continue
  for i,(x,y) in enumerate(zip(av,bv)):
   out['compared']+=1
   equal=(x is None and y is None) or (x is not None and y is not None and abs(x-y)<=1e-9)
   if not equal:out['discrepancies'].append({'field':f,'index':i,'ours':x,'theirs':y})
 return out

def comparison_status(c):
 return 'DISCREPANCY' if c['discrepancies'] else ('PARTIAL' if c['unavailable'] else 'AGREE')

def records_artificial():
 rows=[]
 for a in ARMS:
  for t in TRIALS:
   for suf in ('','_NULL'):
    r={'id':a+suf,'trial':t,'language':LANG[t],'parent':a if suf else None,'S':[[0,0]+[0]*70,[0,1]+[1]*70]}; rows.append(r)
 return rows
def report(rows,trials=TRIALS):
 s=summarize(rows,trials);return s, '\n'.join(f"{a}: original S2={s['arms'][a]['original']['median_S2']}, null S2={s['arms'][a]['null']['median_S2']}, original E8={s['arms'][a]['original']['median_E8']}, paired E8={s['arms'][a]['paired']['E8']['mean']}" for a in ARMS)+'\n'
def physical(hit):
 # Binary rotor: emit state, then XOR the supplied plaintext bit into state.
 # Derive two explicit plaintext streams from target state paths, both initial state 0.
 x=[0]*70;y=[0,1]+[1]*68;y[1+hit]=0
 def enc(p):
  state=0;out=[]
  for v in p:out.append(state);state ^= v
  return out
 def inputs(states):return [states[i]^states[i+1] for i in range(len(states)-1)]+[0]
 return [enc(inputs(x)),enc(inputs(y))]
def artificial_tests():
 # exhaustive binary sequences, all lengths 0..5
 seq=[list(x) for n in range(6) for x in itertools.product(range(2),repeat=n)]
 for a in seq:
  for b in seq: assert pair_nested(a,b)==pair_vector(a,b)
 for lag in range(1,65):
  a=[0]*70;b=[0,1]+[1]*68;b[1+lag]=0;p=pair_nested(a,b);assert p['hits'][lag-1]==1 and sum(p['hits'])==1
  assert p==pair_vector(a,b); assert p==pair_nested([9 if x==0 else 8 for x in a],[9 if x==0 else 8 for x in b])
 assert pair_nested([0,0],[0,1])['opp']==[0]*64
 assert pair_nested([0],[0,1])['reason']=='prefix_only'
 assert pair_nested([0],[0])['reason']=='identical'
 rows=records_artificial();validate_records(rows); m=[measure(r) for r in rows]; assert all(x['E8'] is None for x in m)
 s,prose=report(m);assert s['arms']['K0']['paired']['E8']['missing']==8 and s['arms']['K0']['paired']['E8']['n_valid']==0
 assert statistics.median([1,2,3,4])==2.5
 for typ in ('missing','duplicate','swap','link'):
  v=[dict(r) for r in rows]
  if typ=='missing':v.pop()
  if typ=='duplicate':v[-1]=v[0]
  if typ=='swap':v[0]['trial']=406100001
  if typ=='link':v[1]['parent']='wrong'
  try:validate_records(v);raise RuntimeError('failure undetected '+typ)
  except AssertionError:pass
 # Both fixture types flow through full serialization, report and exact empty rebuild.
 controls={}
 for kind in ('physical','abstract'):
  before=records_artificial();after=records_artificial()
  for r in before:
   if r['id']=='K0': r['S']=physical(1) if kind=='physical' else [[0]*70,[0,1,0]+[1]*67]
  for r in after:
   if r['id']=='K0': r['S']=physical(9) if kind=='physical' else [[0]*70,[0,1]+[1]*8+[0]+[1]*59]
  mb=[measure(r) for r in before];ma=[measure(r) for r in after]; sb,pb=report(mb);sa,pa=report(ma)
  assert sb['arms']['K0']['original']['median_S2']==sa['arms']['K0']['original']['median_S2']==1
  assert sb['arms']['K0']['original']['median_E8']==1 and sa['arms']['K0']['original']['median_E8']==0 and pb!=pa
  raw=json.dumps({'before':before,'after':after},sort_keys=True); rebuilt=json.loads(raw)
  assert report([measure(r) for r in rebuilt['before']])==(sb,pb)
  assert report([measure(r) for r in rebuilt['after']])==(sa,pa)
  controls[kind]={'before_S2':1,'after_S2':1,'before_E8':1,'after_E8':0,'report_changed':True}
 # Exercise all comparison branches and exact nullness, including after reserialization.
 base=measure(rows[0]); fields=['hits','opp','S2','E8','bins_hits','bins_opp']
 assert comparison_status(compare_fields(base,base,fields))=='AGREE'
 missing=dict(base); del missing['E8'];assert comparison_status(compare_fields(base,missing,fields))=='PARTIAL'
 for field in ('hits','opp','bins_hits','bins_opp','S2','E8'):
  changed=json.loads(json.dumps(base))
  if isinstance(changed[field],list):changed[field][0]+=1
  elif changed[field] is None:changed[field]=0
  else:changed[field]+=1
  assert comparison_status(compare_fields(base,changed,fields))=='DISCREPANCY'
 assert len(set(tuple(x) for x in s['selections']))>1
 # Mutations are checked against independently recomputed rows, regardless of serialization/hash.
 original=measure(rows[0]);
 for field in ('hits','opp'):
  altered=json.loads(json.dumps(original));altered[field][0]+=1
  assert json.loads(json.dumps(altered))!=measure(rows[0])
 altered=json.loads(json.dumps(original));del altered['E8'];assert altered!=measure(rows[0])
 return {'exhaustive_pairs':len(seq)**2,'boundary_lags':64,'controls':controls,'record_mutations':'detected','undefined_and_even_median':'pass','rebuild':'pass'}
def runpilot(rows):
 start=time.monotonic();trials=[406100000,406100001];subset=[r for r in rows if r['trial'] in trials];validate_records(subset,trials)
 a=[measure(r) for r in subset]; b=[measure(r,pair_vector) for r in subset];assert a==b
 s,p=report(a,trials); elapsed=time.monotonic()-start
 return {'records':len(a),'two_reducers':'exact','elapsed_seconds':elapsed,'conservative_doubled_full_forecast_seconds':elapsed*8,'reserve_seconds':1200,'within_3h':elapsed*8+1200<10800}
if __name__=='__main__':
 cmd=sys.argv[1];G.mkdir(exist_ok=True)
 if cmd=='preflight':dump(D/'ARTIFICIAL_CHECKS.json',artificial_tests())
 elif cmd=='export':export()
 elif cmd=='pilot':
  rows=[json.loads(x) for x in (G/'input_export.jsonl').open()];dump(D/'PILOT_CHECK.json',runpilot(rows))
 elif cmd=='measure':
  rows=[json.loads(x) for x in (G/'input_export.jsonl').open()];validate_records(rows); start=time.monotonic()
  a=[measure(r) for r in rows];b=[measure(r,pair_vector) for r in rows];assert a==b
  (G/'measurements.jsonl').write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in a));s,p=report(a);dump(G/'summary.json',s);(G/'prose.txt').write_text(p)
  dump(D/'MEASUREMENT_SEAL.json',{'input_export_sha256':sha(G/'input_export.jsonl'),'measurements_sha256':sha(G/'measurements.jsonl'),'summary_sha256':sha(G/'summary.json'),'prose_sha256':sha(G/'prose.txt'),'code_sha256':sha(D/'recount421.py'),'records':len(a),'reducers':'exact','elapsed_seconds':time.monotonic()-start})
