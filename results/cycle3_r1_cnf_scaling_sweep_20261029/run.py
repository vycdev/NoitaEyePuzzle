#!/usr/bin/env python3
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json,time,datetime,itertools,sys,hashlib,statistics
from pathlib import Path
from scipy.stats import beta
import pysat
import encoder as e
R=Path(__file__).resolve().parent; G=R/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-29T20:24:37+00:00')
def checkpoint(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds()
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed_s':elapsed})+'\n')
 if elapsed>=10800:raise RuntimeError('awake deadline')
 return elapsed
def save(p,x):e.dump(p,x)
def export(n,a,seed,tag):
 p,k=e.plant(n,a,seed);save(G/f'{tag}_packet.json',p);save(G/f'{tag}_truth.json',k)
 assert set(p)=={'n','reads','shuffle','words','cipher'}
 return p,k
def route(p,tag,key=None,limit=120,total=150):
 path=G/f'{tag}_packet.json';save(path,p); p=json.loads(path.read_text());r=e.solve(p,limit,key,total)
 out=G/f'{tag}_output.json';save(out,r);start=time.monotonic();v=e.finalize(p,out);verify=time.monotonic()-start
 if r['status']=='SAT' and v!='VALID':raise ValueError('invalid physical witness')
 return {'tag':tag,'output_hash':e.digest(out),'packet_hash':e.digest(path),'verification':v,'verify_s':verify,**{k:v for k,v in r.items() if k!='key'}}
def check_row(row):
 p=G/f"{row['tag']}_packet.json";o=G/f"{row['tag']}_output.json"
 assert e.digest(p)==row['packet_hash'] and e.digest(o)==row['output_hash']
 r=json.loads(o.read_text()); assert row['verification']==e.finalize(json.loads(p.read_text()),o)
 for k in ('status','build_s','load_s','solver_s','extract_s','variables','clauses','stats','process_s'):
  assert row.get(k)==r.get(k)
 assert row['status'] in ('SAT','UNKNOWN_SEARCH','BUILD_OR_LOAD_LIMIT','UNSAT_UNCERTIFIED','ERROR')
 if row['status']=='SAT':assert row['verification']=='VALID'
 if row['status'] in ('SAT','UNKNOWN_SEARCH','UNSAT_UNCERTIFIED'):assert r['build_s']>=0 and r['load_s']>=0 and r['variables']>0 and r['clauses']>0

def barrier():
 checkpoint('before barrier');n=4;reads=[0,2];words=[[0,1],[1,0]];ls=[e.actions(n,reads,a) for a in range(2)];fibers={};p={'n':n,'reads':reads,'shuffle':[1,2,3,0],'words':words}
 for d in itertools.permutations(range(n)):
  for aa in itertools.product(*ls):
   k={'deck':list(d),'actions':list(aa)}; c=e.physical(p,k);fibers.setdefault(tuple(sum(c,[])),[]).append(k)
 counts={'SAT':0,'UNSAT_UNCERTIFIED':0}
 for c in itertools.product(range(n),repeat=4):
  p['cipher']=[list(c[:2]),list(c[2:])];r=e.solve(p,5,total_limit=10);s=r['status'];counts[s]+=1
  if c in fibers:assert s=='SAT' and e.audit(p,r['key']) and r['key'] in fibers[c]
  else:assert s=='UNSAT_UNCERTIFIED'
 assert counts=={'SAT':108,'UNSAT_UNCERTIFIED':148} and sum(map(len,fibers.values()))==600
 save(R/'BARRIER.json',{'keys':600,'packets':256,'counts':counts,'alternative_key':any(len(x)>1 for x in fibers.values())});checkpoint('barrier checkpoint')

def prepare():
 barrier();checkpoint('before controls');rows=[]
 for n,a in ((24,6),(40,8)):
  p,k=export(n,a,291000000+n,f'control_{n}');row=route(p,f'supplied_{n}',k);rows.append(row);check_row(row)
  bad=dict(p);bad['words']=[p['words'][0],p['words'][0]];bad['cipher']=[p['cipher'][0],p['cipher'][0][:]];bad['cipher'][1][0]=(bad['cipher'][1][0]+1)%n
  row=route(bad,f'corrupt_{n}');rows.append(row);check_row(row)
  save(R/'CONTROLS.json',{'rows':rows});checkpoint(f'controls {n} checkpoint')
  if rows[-2]['verification']!='VALID' or row['status']!='UNSAT_UNCERTIFIED':return False
 p,k=export(8,3,291000008,'fixture'); mutations={}
 for mode in ('emission','shuffle','update','reset'):
  outs=[];d=k['deck'][:]
  for word in p['words']:
   if mode!='reset':d=k['deck'][:]
   row=[]
   for a in word:
    t=k['actions'][a]
    if mode=='emission':d=[d[(t[i]+1)%8] for i in range(8)]
    row.append(d[p['reads'][a]])
    if mode=='shuffle':d=[d[(t[i]+2)%8] for i in range(8)]
    elif mode=='update':d=[d[(i+1)%8] for i in range(8)]
    elif mode!='emission':d=[d[(t[i]+1)%8] for i in range(8)]
   outs.append(row)
  mutations[mode]=outs!=p['cipher']
 for n in (4,5,6,8):
  rs=[0,2]; allacts=e.actions(n,[],0)
  for a in range(2):
   admissible=e.actions(n,rs,a)
   assert all((t in admissible)==all((t[r]+1)%n!=rs[a] for r in rs) for t in allacts)
 assert all(mutations.values()) and e.audit(p,k)
 r=route(p,'route_valid',k);check_row(r)
 assert e.solve({'_test_worker_exit':True},1,total_limit=5)['status']=='ERROR'
 assert e.solve(p,1,total_limit=0.000001)['status']=='BUILD_OR_LOAD_LIMIT'
 assert e.solve(p,0.000001,total_limit=10)['status']=='UNKNOWN_SEARCH'
 for bad in ([],[r,r]):
  try:e.aggregate([1],bad);raise AssertionError('accepted')
  except (ValueError,KeyError):pass
 path=G/'route_valid_output.json';original=path.read_text()
 path.write_text('{');assert e.finalize(p,path)=='INVALID_FILE'
 path.write_text(original);obj=json.loads(original);obj['key']['deck']=[0]*8;save(path,obj); assert e.finalize(p,path)=='BAD_WITNESS';r['output_hash']=e.digest(path)
 try:check_row(r);raise AssertionError('bad witness accepted')
 except AssertionError:pass
 path.write_text(original);r['output_hash']=e.digest(path)
 for field,value in [('status','UNSAT_UNCERTIFIED'),('process_s',9999),('variables',1)]:
  bad=dict(r);bad[field]=value
  try:check_row(bad);raise ValueError('fabrication accepted')
  except AssertionError:pass
 save(R/'PREPARATION.json',{'mutation_checks':mutations,'action_enumeration':'exhaustive sizes 4,5,6,8','real_timeout_and_exit':'PASS','bad_row_and_witness_checks':'PASS','controls':'PASS'})
 checkpoint('preparation checkpoint');return True

def pilot():
 checkpoint('before pilot');rows=[]
 for n,a,seed in ((8,3,291010000),(24,6,291010001)):
  p,k=export(n,a,seed,f'pilot_{n}');row=route(p,f'pilot_{n}');check_row(row);rows.append(row);save(R/'PILOT.json',{'rows':rows});checkpoint(f'pilot {n} checkpoint')
 return rows[0]['verification']=='VALID' and rows[1]['status'] in ('SAT','UNKNOWN_SEARCH','BUILD_OR_LOAD_LIMIT')
def main():
 checkpoint('start');ok=prepare()
 if not ok:save(R/'STOP.json',{'reason':'supplied-key or contradictory-reset control did not complete as required'});return
 if not pilot():save(R/'STOP.json',{'reason':'pilot correctness or execution route failed'});return
 elapsed=checkpoint('before freeze');forecast=32*150+1200+600
 if elapsed+forecast>=10800:save(R/'STOP.json',{'reason':'conservative time forecast exceeds deadline','elapsed_s':elapsed,'forecast_s':forecast});return
 order=[(n,a,291100000+100*i+10*j+s) for s in range(4) for i,n in enumerate((24,28,32,40)) for j,a in enumerate((6,8))]
 save(R/'PROTOCOL.json',{'encoder':e.digest(R/'encoder.py'),'wrapper_analysis':e.digest(Path(__file__)),'prior_encoder':e.digest(R.parent/'cycle3_r1_cnf_second_encoding_20261029'/'experiment.py'),'pysat':pysat.__version__,'solver':'Cadical195','order':order,'native_limit_s':120,'process_limit_s':150,'forecast_s':forecast,'elapsed_at_freeze_s':elapsed,'definition':'build starts before action enumeration; load starts at solver constructor; solve starts after loading; extraction starts after solve; parent process time includes process launch and shutdown; verification outside process','statuses':'SAT requires independent physical validation; UNSAT_UNCERTIFIED is discrepancy; UNKNOWN_SEARCH and BUILD_OR_LOAD_LIMIT censored','key_separation':'evaluator-only files; not technical blinding','scope':'synthetic known-text only'})
 checkpoint('freeze checkpoint');rows=[]
 for n,a,seed in order:
  checkpoint(f'before {seed}');p,k=export(n,a,seed,str(seed));del k;row=route(p,str(seed));row.update(n=n,a=a,seed=seed);check_row(row);rows.append(row);save(G/'partial_rows.json',rows);checkpoint(f'{seed} checkpoint')
  if row['status']=='UNSAT_UNCERTIFIED':save(R/'DISCREPANCY.json',{'seed':seed,'reason':'planted legal witness versus solver UNSAT'});break
 if len(rows)!=32:save(R/'STOP.json',{'reason':'UNSAT discrepancy; sweep stopped','rows':len(rows)});return
 save(R/'OUTPUT_SEAL.json',{'sealed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':rows});checkpoint('sealed');evaluate()
def evaluate():
 checkpoint('before evaluation');rows=json.loads((R/'OUTPUT_SEAL.json').read_text())['rows'];order=json.loads((R/'PROTOCOL.json').read_text())['order'];assert [(r['n'],r['a'],r['seed']) for r in rows]==[tuple(x) for x in order]
 comparisons=[]
 for r in rows:
  check_row(r);p=json.loads((G/f"{r['seed']}_packet.json").read_text()); k=json.loads((G/f"{r['seed']}_truth.json").read_text());assert e.audit(p,k);out=json.loads((G/f"{r['seed']}_output.json").read_text());comparisons.append({'seed':r['seed'],'planted_valid':True,'exact_key':out.get('key')==k if r['status']=='SAT' else None})
 cells=[]
 for n in (24,28,32,40):
  for a in (6,8):
   rs=[r for r in rows if r['n']==n and r['a']==a];counts={s:sum(r['status']==s for r in rs) for s in ('SAT','BUILD_OR_LOAD_LIMIT','UNKNOWN_SEARCH','ERROR','UNSAT_UNCERTIFIED')};x=counts['SAT'];interval=[0 if x==0 else beta.ppf(.025,x,5-x),1 if x==4 else beta.ppf(.975,x+1,4-x)];cells.append({'n':n,'a':a,'counts':counts,'sat_exact_95_interval':interval})
 save(R/'AUDIT.json',{'cells':cells,'comparisons':comparisons,'rows':rows,'interpretation':'Exact binomial reference intervals conditional on the frozen synthetic law; four seeds. Censored durations are not completed solve times.'});checkpoint('evaluation checkpoint')

def manifest():
 files=[{'path':str(p.relative_to(R)),**e.digest(p)} for p in sorted(G.rglob('*')) if p.is_file()];save(R/'GENERATED_MANIFEST.json',{'files':files});checkpoint('manifest checkpoint')
if __name__=='__main__':
 if sys.argv[1]=='run':main()
 elif sys.argv[1]=='evaluate':evaluate()
 elif sys.argv[1]=='manifest':manifest()
