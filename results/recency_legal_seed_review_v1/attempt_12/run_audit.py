import hashlib,importlib.util,json,pathlib,subprocess,sys,types
ROOT=pathlib.Path.cwd();AUD=pathlib.Path(__file__).resolve().parent;STARTED=json.loads((AUD/'STARTED.json').read_text(encoding='utf-8-sig'))
with (AUD/'EXECUTION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump({'status':'EXECUTION_STARTED_AFTER_EXCLUSIVE_START_RECORD','source_freeze_sha256':STARTED['source_freeze_sha256'],'menu_sha256':STARTED['menu_sha256']},f,indent=2);f.write('\n')
for row in STARTED['pins']:
 p=ROOT/row['path'] if not pathlib.Path(row['path']).is_absolute() else pathlib.Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
PROD=ROOT/'results/recency_legal_seed_design_v1/attempt_04';sys.path.insert(0,str(PROD));import merge_repair as kernel
runner_path=PROD/'run.py';results={}
class PartialTimeoutScorer:
 instances=[]
 def __init__(self,case,deadline=None):self.cache={};self.model_meta={'synthetic':True};self.calls=0;self.attempted=0;self.batch_count=0;self.fail_batch=0;self.fail_shared=False;self.__class__.instances.append(self)
 def score_batch(self,maps):
  new=list(dict.fromkeys(m for m in maps if m not in self.cache))
  if not new:return {m:self.cache[m]['raw_log_mass'] for m in maps}
  self.batch_count+=1;out={}
  for m in new:
   self.attempted+=1;self.calls+=1;self.cache[m]={'raw_log_mass':float(self.calls),'body_log_masses':[float(self.calls)]};out[m]=float(self.calls)
   if self.batch_count==self.fail_batch:raise RuntimeError('NATIVE_SCORE_TIME_CAP')
  return out
 def close(self):pass

def run_case_smoke(name,body,frontend_map,fail_batch=0):
 d=AUD/'runner_smoke'/name;d.mkdir(parents=True,exist_ok=False)
 case={'case_id':'EN_725','language':'EN','alphabet':'ABCD','ciphertext_bodies':[list(body)]};raw=json.dumps({'cases':[case]}).encode();(d/'SOLVER_INPUT.json').write_bytes(raw)
 (d/'PREPARE_RESULT.json').write_text(json.dumps({'fixture_sha256':hashlib.sha256(raw).hexdigest()}),encoding='utf-8');(d/'TRIAL_MENU.json').write_text('{"synthetic":true}\n',encoding='utf-8')
 weights=d/'weights.txt';weights.write_text('0\n',encoding='ascii')
 spec=importlib.util.spec_from_file_location('attempt04_runner_'+name,runner_path);sm=importlib.util.module_from_spec(spec);spec.loader.exec_module(sm)
 sm.OUT=d;sm.MENU=d/'TRIAL_MENU.json';sm.CASES=['EN_725'];sm.SEEDS=[2026100861];sm.BASE='fake-base';sm.SOFT='fake-soft';sm.WEIGHTS={'EN':weights};sm.checked_started=lambda:{'review_sha256':'synthetic-review','go_sha256':'synthetic-go'};sm.NativeScorer=PartialTimeoutScorer
 sm.gather_maps=lambda obj,out:out.append(tuple(frontend_map))
 old_run=subprocess.run;subprocess.run=lambda *a,**k:types.SimpleNamespace(returncode=0,stdout=b'{"synthetic":true}',stderr=b'')
 PartialTimeoutScorer.instances=[]
 try:
  scorer=PartialTimeoutScorer(None);scorer.fail_batch=fail_batch
  sm.NativeScorer=lambda case,deadline=None:scorer
  sm.run_case('EN_725')
 finally:subprocess.run=old_run
 out=json.loads((d/'CASE_RESULT_EN_725.json').read_text(encoding='utf-8'))
 completion=json.loads((d/'CASE_COMPLETION_EN_725.json').read_text(encoding='utf-8'))
 return out,completion,scorer
# Same exact initial-ranking partial-timeout reproducer as frozen v3.
initial,initial_done,s1=run_case_smoke('initial_score_batch_timeout',[0,1,2],[1,0,0]+[0]*80,fail_batch=2)
assert initial['status']=='UNKNOWN_FAILURE' and initial['selected'] is not None
assert initial['raw_text_score_calls']==2 and initial['raw_text_score_attempted']==2 and initial['raw_text_score_cache_size']==2
assert initial['repair_unique_score_count']==1
results['initial_partial_timeout']={'scorer_calls':s1.calls,'cache_entries':len(s1.cache),'reported_raw_calls':initial['raw_text_score_calls'],'reported_repair_unique_count':initial['repair_unique_score_count'],'counter_consistency':initial['repair_unique_score_count']==len(s1.cache),'fallback_preserved':initial['selected'] is not None}
# Partial timeout inside the repaired-state shared_batch: finally/cache-delta accounting must include the scored successor.
aba_map=[0,1,2,3]+[0]*79
shared,shared_done,s2=run_case_smoke('shared_repair_timeout',[0,1,0,2,3,2],aba_map,fail_batch=3)
assert shared['status']=='UNKNOWN' and shared['repair_status']=='UNKNOWN_TIME_CAP'
assert shared['raw_text_score_calls']==3 and shared['raw_text_score_cache_size']==3 and shared['repair_unique_score_count']==3
assert shared['selected'] is not None and shared_done['preserved_legal_finalist_count']>=1
results['shared_repair_partial_timeout']={'scorer_calls':s2.calls,'cache_entries':len(s2.cache),'reported_raw_calls':shared['raw_text_score_calls'],'reported_repair_unique_count':shared['repair_unique_score_count'],'counter_consistency':shared['repair_unique_score_count']==len(s2.cache),'fallback_preserved':shared['selected'] is not None}
# Adjacent repeated ciphertext label must be surfaced as UNSAT_INPUT, not a completed search with no candidate.
unsat,unsat_done,s3=run_case_smoke('adjacent_repeat_unsat',[0,0,1],[0]*83,fail_batch=0)
assert unsat['status']=='UNSAT_INPUT' and unsat_done['status']=='UNSAT_INPUT' and unsat['selected'] is None
results['unsat_propagation']={'case_status':unsat['status'],'completion_status':unsat_done['status'],'selected':unsat['selected']}
for row in STARTED['pins']:
 p=ROOT/row['path'] if not pathlib.Path(row['path']).is_absolute() else pathlib.Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
record={'status':'ATTEMPT04_TARGETED_REVIEW_PASS_WITH_ONE_ACCOUNTING_CAVEAT','source_freeze_sha256':STARTED['source_freeze_sha256'],'source_freeze_sha256':STARTED['source_freeze_sha256'],'menu_sha256':STARTED['menu_sha256'],'results':results,'scope':'Only changed-runner synthetic timeout/UNSAT controls; unchanged kernel and native scorer controls reused from pinned prior attempts. No full trial, target, actual ciphertext or truth accessed.'}
with (AUD/'COMPLETION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(record,f,indent=2);f.write('\n')
(AUD/'EXECUTION.json').write_text(json.dumps({'status':'EXECUTION_COMPLETE','results':results},indent=2)+'\n',encoding='utf-8')
print(json.dumps(record,indent=2))
