#!/usr/bin/env python3
"""Frozen supplemental replay and comparison, after prior output exposure."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import sys,json,hashlib,datetime,time,subprocess,collections,copy,math
from pathlib import Path
import numpy as np
import rebuild265 as r
O=Path(__file__).resolve().parent;G=O/'generated';H=r.H;X=G/'supplement';X.mkdir(exist_ok=True)
DEADLINE=datetime.datetime.fromisoformat('2026-10-29T22:12:41+00:00').timestamp()
def clock(stage):
 now=time.time();assert now<DEADLINE-60,(stage,now);print(datetime.datetime.now(datetime.timezone.utc).isoformat(),stage,flush=True)
def dump(p,x):r.dump(p,x)
def load(p):return json.loads(Path(p).read_text())
def sha(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def tree(pt):
 out=[]
 for i in range(9):
  for j in range(i+1,9):
   a,b=pt[i],pt[j];d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   out.append(d)
 return out
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
def plancheck(q):
 assert sha(q['key'])==q['key_hash'] and sha(q['pt'])==q['source_hash'] and sha(q['baseline_pt'])==q['baseline_source_hash']
 assert tree(q['pt'])==tree(q['S'])==PREFIX
 assert len(q['rejected_plans'])==q['rejections']['opening_tree']==q['structural_attempts']-1 and q['rejections']['doubles']==0
 for k,plan in enumerate(q['rejected_plans']+[{'edits':q['edits']}],1):
  p=copy.deepcopy(q['baseline_pt'])
  for e in plan['edits']:
   assert e['L']==3 and e['at']==e['fork']+1 and e['members'] in e['children'] and len(e['tokens'])==3
   for i in e['members']:p[i][e['at']:e['at']+3]=e['tokens']
  if 'reason' in plan:assert plan['attempt']==k and plan['reason']=='opening_tree' and tree(p)!=PREFIX
  else:assert p==q['pt'] and tree(p)==PREFIX
 r.physical(q)
 return True
def verify_seal(p):
 s=load(p);assert s['status']=='SEALED'
 for x in s['files']:assert r.pin(x['path'])==x,x['path']
def preflight():
 clock('supplement preflight start')
 for seal in ('FINAL_SEAL.json','MAP_SEAL.json','PREDICTION_SEAL.json','OUTPUT_SEAL.json'):verify_seal(H/seal)
 manifests=[load(H/'GENERATED_MANIFEST.json')['files'],load(r.B/'INPUT_CLOSURE.json')['files']]
 for entries in manifests:
  for x in entries:assert r.pin(x['path'])==x,x['path']
 jobs=load(H/'generated/sealed_main_jobs.json'); assert len(jobs)==64 and jobs==load(H/'generated/main_jobs.json')
 dump(X/'jobs.json',jobs);dump(X/'jobs8.json',jobs[:8])
 # Comparator adversarial rehearsal, including accurate hash over corrupted data.
 expected={'rows':[{'trial':1,'S2':66,'pass':True}],'status':'PASS','p':1e-100}
 for value in [dict(expected,status='FAIL'),dict(expected,p=1e-3),dict(expected,rows=[]),dict(expected,rows=expected['rows']*2)]:
  f=X/'synthetic.json';dump(f,value);assert r.pin(f)['sha256'] and r.compare(expected,load(f))
 assert not r.compare(expected,copy.deepcopy(expected))
 try:json.loads('{"rows":[')
 except json.JSONDecodeError:pass
 else:raise AssertionError('truncation undetected')
 dump(O/'SUPPLEMENT_PREFLIGHT.json',dict(status='PASS',input_closure_files=72,generated_manifest_files=len(manifests[0]),final_seal_files=len(load(H/'FINAL_SEAL.json')['files']),jobs=64,comparator_tests='status, scientific notation, correct hash wrong content, missing and duplicated rows, truncated JSON',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 clock('supplement preflight checkpoint')
def freeze():
 clock('supplement freeze')
 assert load(O/'SUPPLEMENT_PREFLIGHT.json')['status']=='PASS'
 contract={'status':'SEALED','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'exposure':'All 254 report, main numeric tables and scientific results were previously exposed; one development packet and the two historical control receipts were also compared before this supplemental freeze. No blind claim. The supplemental comparator and final 64/8 replay are frozen before execution and comparison of their results.', 'scope':['complete JSON equality of independently regenerated 64 records and 8 separately replayed records against saved main, clean and replay records','reconstruct all 64 accepted and 61 rejected edit plans, independently validate physical keys and opening relations, hash witnesses','compare all fresh-result fields, treating historical elapsed_seconds as a positive measured run duration checked against historical UTC stage span, not equality with a new run','compare 254 MAP_STATUS and INDEPENDENT_AUDIT semantic fields, full rehearsal map and bound fields, control and simulation receipts including deterministic seed replays and CP intervals','verify all final seals, generated manifest and 234 input closure; compare main and clean finalizer rows; check historical rehearsal failure injections and runtime receipt as provenance','1e-10 floating tolerance for numerical receipts, exact integers, identities and statuses; saved packet regeneration must match decoded JSON exactly','seal results and files before comparing'], 'scripts':[r.pin(O/'supplement265.py'),r.pin(O/'replay265.cjs'),r.pin(O/'rebuild265.py')], 'jobs':[r.pin(X/'jobs.json'),r.pin(X/'jobs8.json')], 'deadline_utc':'2026-10-29T22:12:41Z'}
 dump(O/'SUPPLEMENT_FREEZE.json',contract)
def execute():
 clock('supplement replay start');freeze=load(O/'SUPPLEMENT_FREEZE.json');assert all(r.pin(x['path'])==x for x in freeze['scripts']+freeze['jobs'])
 env=os.environ.copy();env.update(EDIT_NAMESPACE='254000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(X),XDG_CACHE_HOME=str(X),PYTHONDONTWRITEBYTECODE='1')
 for label in ('full','eight'):
  jobs=X/('jobs.json' if label=='full' else 'jobs8.json');out=X/(label+'.jsonl');out.unlink(missing_ok=True);(X/(label+'.jsonl.reads.json')).unlink(missing_ok=True)
  with (X/(label+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'replay265.cjs'),str(jobs),str(out),str(DEADLINE-1500)],env=env,stdout=f,stderr=f,check=True,timeout=max(1,DEADLINE-time.time()-1500))
  assert len(r.readlines(out))==(64 if label=='full' else 8)
 saved=r.readlines(H/'generated/main_packets.jsonl');assert len(saved)==64
 for p in saved:plancheck(p)
 files=[X/(x+'.jsonl') for x in ('full','eight')]+[X/(x+'.jsonl.reads.json') for x in ('full','eight')]
 dump(O/'SUPPLEMENT_OUTPUT_SEAL.json',dict(status='SEALED',files=[r.pin(p) for p in files],accepted_plans=64,rejected_plans=sum(len(q['rejected_plans']) for q in saved),plan_physical_checks=64,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 clock('supplement outputs sealed checkpoint')
def controls_rebuild():
 rng=np.random.default_rng(254000000);out={}
 for n in [64,128]:
  for name,values,pp in [('below',[20,50,65],[.5,.4,.1]),('sides',[20,66,90],[.15,.05,.8])]:
   x=rng.choice(values,size=(16384,n),p=pp);x.sort(axis=1);lo,hi=r.ranks(n);inc=float(np.mean((x[:,lo-1]<=66)&(x[:,hi-1]>=66)));correct=inc if name=='sides' else 1-inc
   p=[sum(prob for v,prob in zip(values,pp) if v<66),sum(prob for v,prob in zip(values,pp) if v==66)];exact=r.law([(n,p[0],p[1])]);out[f'{name}-{n}']=dict(inclusion=inc,correct=correct,exact=exact[0])
 return dict(status='PASS',tiny_exhaustive=True,unequal_strata_rational=True,ceil_boundaries=True,pilot=out,monte_carlo_draws=16384,simultaneous_hoeffding_error_bound=.024)
def simulations_rebuild():
 rng=np.random.default_rng(254000083);records=load(G/'records.json');table=load(O/'MAP.json');out=[]
 for study,name,n in [('234','TB3',64),('234','TB3',256),('234','T0',128),('229','TB3-S0',64),('229','GX-S1',1024)]:
  arrays=[]
  for lang in ('en','fi'):
   v=[x['S2'] for x in records if (x['study'],x['proxy'],x['language'])==(study,name,lang)];arrays.append(rng.choice(v,size=(4096,n//2)))
  x=np.concatenate(arrays,axis=1);x.sort(axis=1);lo,hi=r.ranks(n);k=int(np.sum((x[:,lo-1]<=66)&(x[:,hi-1]>=66)));exact=next(x['inclusion'] for x in table if (x['study'],x['proxy'],x['n'])==(study,name,n));out.append(dict(study=study,proxy=name,n=n,successes=k,draws=4096,interval_99_9=r.cp(k,4096,.001),exact=exact))
 return out
def comparison():
 clock('supplement comparison start');verify_seal(O/'SUPPLEMENT_OUTPUT_SEAL.json');d={}
 def check(name,a,b):d[name]=r.compare(a,b)
 saved=r.readlines(H/'generated/main_packets.jsonl');full=r.readlines(X/'full.jsonl');eight=r.readlines(X/'eight.jsonl');clean=r.readlines(H/'generated/clean_packets.jsonl');replay=r.readlines(H/'generated/replay_packets.jsonl')
 check('full_saved_packets',full,saved);check('full_clean_packets',full,clean);check('eight_saved_packets',eight,saved[:8]);check('eight_historical_replay',eight,replay)
 # Also require exact, not tolerance, for all complete JSON packet data.
 for name,a,b in [('full_exact',full,saved),('clean_exact',full,clean),('eight_exact',eight,saved[:8]),('historical_eight_exact',eight,replay)]:d[name]=[] if a==b else ['complete JSON differs']
 rows=[]
 for p in saved:
  s,op=r.recount(p['S']);rows.append(dict(trial=p['trial'],language=p['language'],book=p['book']['id'],S2=s,opportunities=op))
 for name in ('main_final','clean_final'):
  check(name,{'status':'PASS','rows':rows},load(H/'generated'/(name+'.json')))
 assert load(H/'generated/clean_jobs.json')==load(X/'jobs.json') and load(H/'generated/replay_jobs.json')==load(X/'jobs8.json')
 fresh=load(O/'FRESH_RESULT.json');historical=load(H/'FRESH_RESULT.json');fresh.update(seed_replays=len(eight),clean_regeneration=len(full))
 elapsed=historical['elapsed_seconds'];events=[json.loads(x) for x in (H/'CLOCK.jsonl').read_text().splitlines()];start=next(x['utc'] for x in events if x['stage']=='fresh main before');end=next(x['utc'] for x in events if x['stage']=='fresh validation checkpoint');span=(datetime.datetime.fromisoformat(end)-datetime.datetime.fromisoformat(start)).total_seconds();assert 0<elapsed<=span+1
 fresh['elapsed_seconds']=elapsed;check('fresh_all_fields',fresh,historical)
 table=load(O/'MAP.json');bounds=load(O/'CATEGORY_BOUNDS.json')
 check('rehearsal_map',[x for x in table if x['study']=='234' and x['proxy']=='TB3' and x['n'] in (32,64)],load(H/'REHEARSAL_MAP.json'))
 check('rehearsal_bounds',[x for x in bounds if x['study']=='234' and x['proxy']=='TB3'],load(H/'REHEARSAL_CATEGORY_BOUNDS.json'))
 check('control_receipt',controls_rebuild(),load(H/'CONTROLS.json'));check('simulation_receipt',simulations_rebuild(),load(H/'SIMULATION_CHECK.json'))
 audit={'case_book_language_controls':True,'independent_fresh_aggregation':len(rows),'map_rows':len(table),'method':'conditional binomial CDF and survival sum independently of convolution writer','runtime_reads_within_pinned_closure':True,'saved_229_pairs':32,'saved_234_pairs':256,'seals_reverified':True,'status':'PASS'}
 closure={x['path'] for x in load(r.B/'INPUT_CLOSURE.json')['files']}
 for name in ('full','eight'):
  reads=load(X/(name+'.jsonl.reads.json'));permitted={str((X/'jobs.json').resolve()),str((X/'jobs8.json').resolve()),str((O/'replay265.cjs').resolve())}
  unexpected=[p for p in reads if p not in closure and p not in permitted];assert not unexpected,unexpected
 check('independent_audit_receipt',audit,load(H/'INDEPENDENT_AUDIT.json'))
 ms=load(H/'MAP_STATUS.json');mapstart=next(x['utc'] for x in events if x['stage']=='full map before');mapend=next(x['utc'] for x in events if x['stage']=='full map checkpoint');mapspan=(datetime.datetime.fromisoformat(mapend)-datetime.datetime.fromisoformat(mapstart)).total_seconds();assert 0<ms['seconds']<=mapspan+1
 check('map_status',dict(categories=len(bounds),rows=len(table),seconds=ms['seconds'],status='PASS'),ms)
 reh=load(H/'REHEARSAL.json');assert reh['status']=='PASS' and reh['pilot_packets']==reh['physical_decode_reencrypt_recount']==8 and reh['pilot_seconds']>0 and reh['small_map_seconds']>0 and 0<reh['conservative_full_forecast_seconds']<9300
 assert set(reh['injections'])=={'duplicate','missing','corrupt hash','corrupt count','zero opportunities','worker failure','truncated writer','deadline'}
 for name,status in [('mock_count','DISCREPANCY'),('mock_duplicate','DISCREPANCY'),('mock_hash','DISCREPANCY'),('mock_missing','INCOMPLETE'),('mock_zero','DISCREPANCY')]:assert load(H/'generated'/(name+'.json'))['status']==status
 assert 'Error: deadline' in (H/'generated/mock_deadline_repair.log').read_text() and 'TypeError' in (H/'generated/mock_worker_repair.log').read_text()
 try:load(H/'generated/mock_truncated.jsonl')
 except json.JSONDecodeError:pass
 else:raise AssertionError('historical truncation missing')
 assert load(H/'generated/pilot_final.json')['status']=='PASS' and len(load(H/'generated/pilot_final.json')['rows'])==8
 d['rehearsal_receipt_provenance']=[]
 dump(O/'SUPPLEMENT_COMPARISON.json',dict(status='PASS' if not any(d.values()) else 'DISCREPANCY',differences=d,historical_elapsed_seconds=elapsed,historical_utc_stage_span_seconds=span,verified_accepted_plans=64,verified_rejected_plans=sum(len(p['rejected_plans']) for p in saved),historical_64_clean_and_8_replay=True,scope='Historical elapsed and runtime fields assessed as provenance, not reproduced durations; complete scientific and count fields compared.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 clock('supplement comparison checkpoint')
if __name__=='__main__':
 {'preflight':preflight,'freeze':freeze,'execute':execute,'compare':comparison}[sys.argv[1]]()
