#!/usr/bin/env python3
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[x]='1'
import datetime, time, json, itertools, sys, shutil, statistics, hashlib, subprocess
from pathlib import Path
from scipy.stats import beta
import pysat
import encoder as e
import independent as independent
R=Path(__file__).resolve().parent; G=R/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-29T23:41:05+00:00'); END=10800
ORDER=[(n,6,373100000+100*i+s) for s in range(4) for i,n in enumerate((16,20,24))]
STATUSES=('SAT','UNKNOWN_SEARCH','BUILD_OR_LOAD_LIMIT','ERROR','UNSAT_UNCERTIFIED')
def ck(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds()
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed_s=elapsed))+'\n')
 if elapsed>=END:raise RuntimeError('hard time limit')
 return elapsed
def save(p,x):e.dump(p,x)
def load(p):return json.loads(p.read_text())
def scatter(p,k):
 n=p['n']; rs=p['reads']; d0=k['deck']; ts=k['actions']
 assert rs==list(range(0,2*len(rs),2)) and p['shuffle']==[(i+1)%n for i in range(n)]
 assert sorted(d0)==list(range(n)) and len(ts)==len(rs)
 for a,t in enumerate(ts):
  assert sorted(t)==list(range(n)); moved=[i for i in range(n) if t[i]!=i]; assert len(moved) in (0,3)
  if moved: assert t[t[t[moved[0]]]]==moved[0]
  assert all((t[r]+1)%n!=rs[a] for r in rs)
 for word,cs in zip(p['words'],p['cipher']):
  assert len(word)==len(cs); deck=d0[:]
  for a,c in zip(word,cs):
   assert deck[rs[a]]==c and [b for b,r in enumerate(rs) if deck[r]==c]==[a]
   t=ts[a]; deck=[deck[(t[x]+1)%n] for x in range(n)]
 assert len(p['words'])==len(p['cipher'])
def export(n,a,seed,tag):
 p,k=independent.plant(n,a,seed);assert (p,k)==e.plant(n,a,seed);save(G/f'{tag}_packet.json',p);save(G/f'{tag}_truth.json',k);return p,k
def route(p,tag,key=None,limit=600,total=660):
 pf=G/f'{tag}_packet.json';save(pf,p);p=load(pf); out=e.solve(p,limit,key,total);of=G/f'{tag}_output.json';save(of,out)
 t=time.monotonic(); v=e.finalize(p,of)
 if out['status']=='SAT':scatter(p,out['key']);assert v=='VALID'
 return {'tag':tag,'packet_hash':e.digest(pf),'output_hash':e.digest(of),'verification':v,'verify_s':time.monotonic()-t,**{k:v for k,v in out.items() if k!='key'}}
def check(r):
 p=G/f"{r['tag']}_packet.json";o=G/f"{r['tag']}_output.json"
 if e.digest(p)!=r['packet_hash'] or e.digest(o)!=r['output_hash']:raise ValueError('hash mismatch')
 out=load(o); packet=load(p)
 for k in ('status','build_s','load_s','solver_s','extract_s','variables','clauses','stats','process_s'):
  if r.get(k)!=out.get(k):raise ValueError('row mismatch '+k)
 if r['status'] not in STATUSES or r['verification']!=e.finalize(packet,o):raise ValueError('status/verification mismatch')
 if r['status']=='SAT':
  if r['verification']!='VALID':raise ValueError('invalid witness')
  try:scatter(packet,out['key'])
  except (AssertionError,IndexError,KeyError,TypeError,ValueError) as ex:raise ValueError('invalid scatter witness') from ex
 if r['status'] in ('SAT','UNKNOWN_SEARCH','UNSAT_UNCERTIFIED'):
  if not (r['build_s']>=0 and r['load_s']>=0 and r['variables']>0 and r['clauses']>0):raise ValueError('bad counts/times')
 if r['process_s']<0 or r['verify_s']<0:raise ValueError('negative time')
def aggregate(rows,order):
 if len(rows)!=len(order) or [(r['n'],r['a'],r['seed']) for r in rows]!=order or len({r['seed'] for r in rows})!=len(rows):raise ValueError('missing/duplicate/order')
 for r in rows:check(r)
 cells=[]
 for n in sorted(set(x[0] for x in order)):
  group=[r for r in rows if r['n']==n]; x=sum(r['status']=='SAT' for r in group); count=len(group)
  ci=[0 if x==0 else float(beta.ppf(.025,x,count-x+1)),1 if x==count else float(beta.ppf(.975,x+1,count-x))]
  cells.append(dict(n=n,a=group[0]['a'],counts={s:sum(r['status']==s for r in group) for s in STATUSES},interval=ci,success_solver_median_s=statistics.median(r['solver_s'] for r in group if r['status']=='SAT') if x else None))
 return {'cells':cells,'rows':rows,'limits_s':{'native':600,'whole_case':660},'verdict':'DISCREPANCY' if any(r['status'] in ('ERROR','UNSAT_UNCERTIFIED') for r in rows) else 'ALL_CAPPED' if not any(r['status']=='SAT' for r in rows) else 'MEASURED_EDGE'}
def reject(fn):
 try:fn()
 except (ValueError,KeyError,TypeError,json.JSONDecodeError):return
 raise RuntimeError('rejection test accepted mutation')
def barrier():
 n=4;rs=[0,2];words=[[0,1],[1,0]];ls=[e.actions(n,rs,a) for a in range(2)]; fibers={};p={'n':n,'reads':rs,'shuffle':[1,2,3,0],'words':words}
 for d in itertools.permutations(range(n)):
  for aa in itertools.product(*ls):
   k={'deck':list(d),'actions':list(aa)};c=independent.scatter(p,k,False);fibers.setdefault(tuple(sum(c,[])),[]).append(k)
 counts={'SAT':0,'UNSAT_UNCERTIFIED':0}
 for c in itertools.product(range(n),repeat=4):
  p['cipher']=[list(c[:2]),list(c[2:])]; r=e.solve(p,5,total_limit=10);counts[r['status']]+=1
  if c in fibers:assert r['status']=='SAT' and r['key'] in fibers[c];scatter(p,r['key'])
  else:assert r['status']=='UNSAT_UNCERTIFIED'
 assert sum(map(len,fibers.values()))==600 and sum(counts.values())==256
 return {'keys':600,'packets':256,'counts':counts}
def report(data):
 lines=['# Cycle3 three-body scaling replication, October 30, 2026','',f"Verdict: **{data['verdict']}**. Synthetic known-text only; native search cap **600 seconds**, whole worker cap **660 seconds**. No readable Eye text appeared; no Eye input was used.",'','| N / A | SAT | search UNKNOWN | build/load limit | error / UNSAT | exact 95% conditional interval | successful-case median native s |','| --- | ---: | ---: | ---: | ---: | --- | ---: |']
 for c in data['cells']:
  q=c['counts']; med=c['success_solver_median_s'];lines.append(f"| {c['n']} / {c['a']} | {q['SAT']}/4 | {q['UNKNOWN_SEARCH']} | {q['BUILD_OR_LOAD_LIMIT']} | {q['ERROR']} / {q['UNSAT_UNCERTIFIED']} | [{c['interval'][0]:.4f}, {c['interval'][1]:.4f}] | {med:.3f} |" if med is not None else f"| {c['n']} / {c['a']} | {q['SAT']}/4 | {q['UNKNOWN_SEARCH']} | {q['BUILD_OR_LOAD_LIMIT']} | {q['ERROR']} / {q['UNSAT_UNCERTIFIED']} | [{c['interval'][0]:.4f}, {c['interval'][1]:.4f}] | unavailable |")
 lines+=['','The exact Clopper–Pearson intervals are conditional reference intervals for four seeds from this synthetic law, not precise success rates. Medians include successful cases only. Censored times are not completed solve times. No N83 runtime law, family exclusion, uniqueness claim or recovery-gate credit follows.','','Per-case statuses, construction, load, search, extraction, physical verification, total worker times, counts and available statistics are in [AUDIT.json](../results/cycle3_three_body_scaling_replication_20261030/AUDIT.json). A null field or absent field means unavailable, not zero. Worker watchdog durations include scheduling and termination overhead.','','Preparation, controls, pilots, immutable code hashes, case order and forecast are in [PREPARATION.json](../results/cycle3_three_body_scaling_replication_20261030/PREPARATION.json), [PILOT.json](../results/cycle3_three_body_scaling_replication_20261030/PILOT.json), and [PROTOCOL.json](../results/cycle3_three_body_scaling_replication_20261030/PROTOCOL.json). Closed outputs and report were sealed before generating keys were opened; this is dataflow separation, not technical blinding. Post-seal independent physical and seed replay, and clean rebuild are in [REBUILD.json](../results/cycle3_three_body_scaling_replication_20261030/REBUILD.json).','', 'The unchanged 291 encoder uses the 274 action enumeration and clauses, CaDiCaL195, supplied readers 2a, +1 shuffle, reset deck, identity/oriented three-cycles, universal ejection and 40/48/56 source lengths. Another legal witness is valid without establishing uniqueness. No solver/source tuning or historical case substitution was used. [Reproduction and manifest](../results/cycle3_three_body_scaling_replication_20261030/REPRODUCE.md) describe ignored generated artifacts.']
 return '\n'.join(lines)+'\n'
def rehearsal():
 # Real worker statuses, serialized into twelve distinct production-shaped rows.
 p,k=export(8,3,373000090,'rehearsal_source'); sat=route(p,'rehearsal_sat',k); unknown=route(p,'rehearsal_unknown',limit=.000001,total=10); build=route(p,'rehearsal_build',limit=1,total=.000001); err=e.solve({'_test_worker_exit':True},1,total_limit=5)
 assert sat['status']=='SAT' and unknown['status']=='UNKNOWN_SEARCH' and build['status']=='BUILD_OR_LOAD_LIMIT' and err['status']=='ERROR'
 save(G/'rehearsal_error_packet.json',{'_test_worker_exit':True});save(G/'rehearsal_error_output.json',err);error={'tag':'rehearsal_error','packet_hash':e.digest(G/'rehearsal_error_packet.json'),'output_hash':e.digest(G/'rehearsal_error_output.json'),'verification':'ERROR','verify_s':0,**err}
 unsat=load(R/'generated'/'control_rows.json')[-1]
 for mode in ('emission','shuffle','update','reset'):
  outputs=[];deck=k['deck'][:]
  for word in p['words']:
   if mode!='reset':deck=k['deck'][:]
   row=[]
   for a in word:
    t=k['actions'][a]
    if mode=='emission':deck=[deck[(t[x]+1)%8] for x in range(8)]
    row.append(deck[p['reads'][a]])
    if mode=='shuffle':deck=[deck[(t[x]+2)%8] for x in range(8)]
    elif mode=='update':deck=[deck[(x+1)%8] for x in range(8)]
    elif mode!='emission':deck=[deck[(t[x]+1)%8] for x in range(8)]
   outputs.append(row)
  assert outputs!=p['cipher']
 order=[(n,6,900000+100*i+s) for s in range(4) for i,n in enumerate((16,20,24))]; rows=[]
 for j,(n,a,seed) in enumerate(order):
  src=(sat,unknown,build,error,unsat)[j%5]; tag=f'rehearsal_{j}';shutil.copyfile(G/f"{src['tag']}_packet.json",G/f'{tag}_packet.json');shutil.copyfile(G/f"{src['tag']}_output.json",G/f'{tag}_output.json');r=dict(src,tag=tag,n=n,a=a,seed=seed);rows.append(r)
 result=aggregate(rows,order); text=report(result);save(G/'rehearsal_audit.json',result);(G/'rehearsal_report.md').write_text(text)
 # Reconstruct the entire serialized rehearsal report in an empty destination.
 d=G/'rehearsal_independent'; shutil.rmtree(d,ignore_errors=True)
 subprocess.run([sys.executable,str(R/'independent_report.py'),str(G/'rehearsal_audit.json'),str(G/'rehearsal_report.md'),str(d)],check=True,capture_output=True)
 # Independent rerun after serialization of all twelve rows.
 assert aggregate(load(G/'rehearsal_audit.json')['rows'],order)==result and report(result)==(G/'rehearsal_report.md').read_text(); subprocess.run([sys.executable,str(R/'comparator_330_reference.py'),str(G/'rehearsal_audit.json'),str(G/'rehearsal_report.md')],check=True,capture_output=True)
 reject(lambda:aggregate(rows[:-1],order));reject(lambda:aggregate(rows[:-1]+[rows[0]],order))
 for field,value in [('status','ERROR'),('process_s',9999),('variables',1)]:
  bad=[dict(r) for r in rows];bad[0][field]=value;reject(lambda:aggregate(bad,order))
 path=G/'rehearsal_0_output.json'; orig=path.read_text();path.write_text('{');reject(lambda:aggregate(rows,order));path.write_text(orig)
 obj=json.loads(orig);obj['key']['deck']=[0]*8;save(path,obj);bad=[dict(r) for r in rows];bad[0]['output_hash']=e.digest(path);reject(lambda:aggregate(bad,order));path.write_text(orig)
 return {'real_statuses':[sat['status'],unknown['status'],build['status'],err['status'],unsat['status']],'twelve_row_report_rebuild':'PASS','missing_duplicate_truncated_invalid_rehashed_status_timing_count':'REJECTED'}
def controls():
 rows=[]
 for n in (16,24):
  p,k=export(n,6,373000000+n,f'control_{n}');r=route(p,f'control_{n}',k);check(r);assert r['status']=='SAT';rows.append(r)
  bad=dict(p);bad['words']=[p['words'][0],p['words'][0]];bad['cipher']=[p['cipher'][0],p['cipher'][0][:]];bad['cipher'][1][0]=(bad['cipher'][1][0]+1)%n
  r=route(bad,f'contradict_{n}',k);check(r);assert r['status']=='UNSAT_UNCERTIFIED';rows.append(r)
 save(G/'control_rows.json',rows);return rows
def cnf_hash(p):
 class Capture(Exception): pass
 class Grab:
  def __init__(self,bootstrap_with):
   h=hashlib.sha256()
   for c in bootstrap_with: h.update((' '.join(map(str,c))+' 0\n').encode())
   raise Capture(h.hexdigest())
 old=e.Cadical195;e.Cadical195=Grab
 try: e._solve(p,1)
 except Capture as x: return str(x)
 finally: e.Cadical195=old
 raise RuntimeError('no CNF')
def main():
 ck('start');t=time.monotonic();b=barrier();ck('barrier complete');subprocess.run([sys.executable,str(R/'key_projection_check.py')],check=True);ck('600 supplied keys complete');subprocess.run([sys.executable,str(R/'projected_oracle.py')],check=True);ck('projected oracle complete');c=controls();ck('controls complete');reh=rehearsal();ck('rehearsal complete');save(R/'PREPARATION.json',{'barrier':b,'controls':c,'rehearsal':reh,'elapsed_s':time.monotonic()-t})
 pilots=[]
 for n,a,seed in ((8,3,373010000),(20,6,373010100)):
  ck(f'before pilot {n}');p,k=export(n,a,seed,f'pilot_{n}');r=route(p,f'pilot_{n}');check(r);scatter(p,k);assert e.plant(n,a,seed)==(p,k);pilots.append(r);save(R/'PILOT.json',{'rows':pilots});ck(f'pilot {n} complete')
 assert pilots[0]['status']=='SAT' and pilots[1]['status']=='SAT'
 t=time.monotonic()
 for n,a,seed in ORDER:
  seed-=50000; p,k=independent.plant(n,a,seed);scatter(p,k);assert e.plant(n,a,seed)==(p,k); cnf_hash(p)
 validation=time.monotonic()-t; elapsed=ck('before forecast');preparation=load(R/'PREPARATION.json')['elapsed_s']; forecast=12*660+2*(validation+preparation)+1200
 save(R/'FORECAST.json',{'elapsed_s':elapsed,'measured_12_seed_replay_physical_s':validation,'overhead_allowance_s':2*(validation+preparation),'12_hard_case_caps_s':7920,'delivery_s':1200,'forecast_s':forecast,'fits':elapsed+forecast<END})
 if elapsed+forecast>=END:save(R/'STOP.json',{'verdict':'RUNTIME_STOP','reason':'worst-case forecast exceeds limit'});return
 save(R/'PROTOCOL.json',{'order':ORDER,'native_s':600,'whole_s':660,'solver':'Cadical195','pysat':pysat.__version__,'encoder':e.digest(R/'encoder.py'),'runner':e.digest(R/'run.py'),'source_274':e.digest(R/'encoding_274_reference.py'),'comparator':e.digest(R/'comparator_330_reference.py'),'independent':e.digest(R/'independent.py'),'projection':e.digest(R/'key_projection_check.py'),'projected_oracle':e.digest(R/'projected_oracle.py'),'independent_report':e.digest(R/'independent_report.py'),'freeze_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'key_separation':'separate evaluator export, not technical blinding','status_rules':STATUSES,'source_lengths':[40,48,56],'source_and_solver':'unchanged frozen 291; no tuning','forecast_s':forecast})
 ck('freeze');rows=[]
 for n,a,seed in ORDER:
  ck(f'before {seed}');p,k=export(n,a,seed,str(seed));del k; ch=cnf_hash(p);r=route(p,str(seed));r['cnf_sha256']=ch;r.update(n=n,a=a,seed=seed);check(r);rows.append(r);save(G/'partial_rows.json',rows);ck(f'completed {seed}')
  if r['status'] in ('ERROR','UNSAT_UNCERTIFIED'):save(R/'STOP.json',{'verdict':'DISCREPANCY','seed':seed,'status':r['status']});return
 data=aggregate(rows,ORDER);save(R/'AUDIT.json',data);(R.parent.parent/'notes'/'CYCLE3_THREE_BODY_SCALING_REPLICATION_20261030.md').write_text(report(data));save(R/'OUTPUT_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'audit':e.digest(R/'AUDIT.json'),'report':e.digest(R.parent.parent/'notes'/'CYCLE3_THREE_BODY_SCALING_REPLICATION_20261030.md'),'rows':rows});ck('sealed');rebuild();d=G/'independent_report';shutil.rmtree(d,ignore_errors=True);subprocess.run([sys.executable,str(R/'independent_report.py'),str(R/'AUDIT.json'),str(R.parent.parent/'notes'/'CYCLE3_THREE_BODY_SCALING_REPLICATION_20261030.md'),str(d)],check=True);ck('independent report complete')
def rebuild():
 ck('before post-seal rebuild');seal=load(R/'OUTPUT_SEAL.json'); data=aggregate(seal['rows'],ORDER);assert e.digest(R/'AUDIT.json')==seal['audit'] and e.digest(R.parent.parent/'notes'/'CYCLE3_THREE_BODY_SCALING_REPLICATION_20261030.md')==seal['report'];d=G/'clean_rebuild';d.mkdir(exist_ok=True);save(d/'audit.json',data);(d/'report.md').write_text(report(data));assert load(d/'audit.json')==load(R/'AUDIT.json') and (d/'report.md').read_text()==(R.parent.parent/'notes'/'CYCLE3_THREE_BODY_SCALING_REPLICATION_20261030.md').read_text()
 subprocess.run([sys.executable,str(R/'comparator_330_reference.py'),str(d/'audit.json'),str(d/'report.md')],check=True,capture_output=True)
 for r in seal['rows']:
  n,a,seed=r['n'],r['a'],r['seed'];p=load(G/f'{seed}_packet.json');k=load(G/f'{seed}_truth.json');assert independent.plant(n,a,seed)==(p,k) and e.plant(n,a,seed)==(p,k);scatter(p,k);assert cnf_hash(p)==r['cnf_sha256']
  out=load(G/f'{seed}_output.json')
  if r['status']=='SAT':scatter(p,out['key'])
 save(R/'REBUILD.json',{'cases':len(seal['rows']),'seed_regeneration':'PASS','all_generating_keys_scatter':'PASS','all_SAT_witnesses_scatter':'PASS','clean_audit_and_report':'MATCH','cnf_hashes':'MATCH','sat_witnesses':sum(r['status']=='SAT' for r in seal['rows'])});ck('rebuild complete')
if __name__=='__main__':
 try:main()
 except Exception as ex:
  save(R/'STOP.json',{'verdict':'INVALID','exception':repr(ex)});raise
