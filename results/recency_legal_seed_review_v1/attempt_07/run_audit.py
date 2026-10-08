import hashlib,importlib.util,json,pathlib,sys,types
ROOT=pathlib.Path.cwd();AUD=pathlib.Path(__file__).resolve().parent
STARTED=json.loads((AUD/'STARTED.json').read_text(encoding='utf-8-sig'))
with (AUD/'EXECUTION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump({'status':'EXECUTION_STARTED_AFTER_EXCLUSIVE_START_RECORD','source_pin_sha256':STARTED['source_pin_sha256'],'menu_sha256':STARTED['menu_sha256']},f,indent=2);f.write('\n')
for row in STARTED['pins']:
 p=ROOT/row['path'] if not pathlib.Path(row['path']).is_absolute() else pathlib.Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
import subprocess
prod=ROOT/'results/recency_legal_seed_design_v1/attempt_03';sys.path.insert(0,str(prod));import merge_repair as kernel
REAL_HARD_LEGAL=kernel.hard_legal_anneal
run_path=prod/'run.py';exe=str(prod/'contextual_text_scorer.exe')
menu=json.loads((AUD/'MENU.json').read_text(encoding='utf-8-sig'));cfg=menu['tiny_text_model'];alphabet=cfg['alphabet'];A=len(alphabet)
records=[((q,),n) for q,n in cfg['unigrams']]+[(tuple(t),n) for t,n in cfg['ngrams']]
words=[(tuple(w),float(q)) for w,q in cfg['words']];bodies=cfg['bodies']
lines=[f'{A} {len(records)}']
for t,n in records:lines.append(str(len(t))+' '+' '.join(map(str,t))+' '+str(n))
lines.append(str(len(words)))
for w,q in words:lines.append(str(len(w))+' '+' '.join(map(str,w))+' '+format(q,'.17g'))
lines.append(str(len(bodies)))
for b in bodies:lines.append(str(len(b))+' '+' '.join(map(str,b)))
prefix='\n'.join(lines)+'\n'
def b4(x):
 m=[0]*83
 for i in range(8):m[i]=x%4;x//=4
 return tuple(m)
def make_smoke(name,mode,body=(0,1,2),partial_timeout=False,chain_cap=False):
 d=AUD/'runner_smoke'/name;d.mkdir(parents=True,exist_ok=False)
 case={'case_id':'EN_725','language':'EN','alphabet':alphabet,'ciphertext_bodies':[list(body)]}
 raw=json.dumps({'cases':[case]}).encode();(d/'SOLVER_INPUT.json').write_bytes(raw)
 (d/'PREPARE_RESULT.json').write_text(json.dumps({'fixture_sha256':hashlib.sha256(raw).hexdigest()}),encoding='utf-8')
 (d/'TRIAL_MENU.json').write_text('{"synthetic":true}\n',encoding='utf-8')
 weights=d/'weights.txt';weights.write_text('0\n',encoding='ascii')
 sp=importlib.util.spec_from_file_location('runner_'+name,run_path);sm=importlib.util.module_from_spec(sp);sp.loader.exec_module(sm)
 sm.OUT=d;sm.MENU=d/'TRIAL_MENU.json';sm.CASES=['EN_725'];sm.SEEDS=[2026100861];sm.BASE='synthetic-base';sm.SOFT='synthetic-soft';sm.WEIGHTS={'EN':weights};sm.TEXT_EXE=exe
 sm.checked_started=lambda:{'review_sha256':'synthetic-review','go_sha256':'synthetic-go'}
 sm.model_prefix=lambda c:(prefix,{'fixture':'tiny independent model'},alphabet)
 old_run=subprocess.run;subprocess.run=lambda *a,**k:types.SimpleNamespace(returncode=0,stdout=b'{"fixture":true}',stderr=b'')
 instances=[]
 if partial_timeout:
  class PartialTimeoutScorer:
   def __init__(self,case,deadline=None):self.cache={};self.calls=0;self.request_batches=0;instances.append(self)
   def score_batch(self,maps):
    self.request_batches+=1;out={}
    for m in dict.fromkeys(maps):
     self.calls+=1;self.cache[m]={'raw_log_mass':float(self.calls),'body_log_masses':[float(self.calls)]};out[m]=float(self.calls)
     if self.request_batches==2:raise RuntimeError('NATIVE_SCORE_TIME_CAP')
    return out
   def close(self):pass
  sm.NativeScorer=PartialTimeoutScorer
 def gather(obj,out):
  if mode=='over_budget':out.extend(b4(i) for i in range(1,20002))
  elif mode=='one_map':out.append(tuple([0]*83))
  elif mode=='different_map':out.append(b4(1))
  elif mode=='unsat_map':out.append(tuple([0]*83))
 sm.gather_maps=gather
 if chain_cap:
  def fake_anneal(bodies,seed_maps,vocab,score,**kwargs):
   m=seed_maps[0];v=score(m);row={'map':list(m),'joint_score':v,'chain_seed':kwargs['chain_seeds'][0],'final_score':v}
   return {'status':'UNKNOWN_SCORE_CAP','best_legal_maps':[row],'chain_best_maps':[row],'accepted_moves':0,'attempted_moves':1,'unique_maps_scored':1,'time_cap_hit':False}
  kernel.hard_legal_anneal=fake_anneal
 try:sm.run_case('EN_725')
 finally:
  subprocess.run=old_run
  kernel.hard_legal_anneal=REAL_HARD_LEGAL
 return json.loads((d/'CASE_RESULT_EN_725.json').read_text(encoding='utf-8')),(instances[0] if instances else None)
results={}
cap,_=make_smoke('shared_raw_cap','over_budget')
assert cap['status']=='UNKNOWN' and cap['repair_status']=='UNKNOWN_SHARED_SCORE_CAP' and cap['repair_unique_score_count']==1 and cap['selected'] is not None
results['shared_raw_cap']={'status':cap['status'],'repair_unique_score_count':cap['repair_unique_score_count'],'fallback_finalist_preserved':True}
chain,_=make_smoke('chain_cap_finalize','one_map',chain_cap=True)
assert chain['status']=='UNKNOWN' and chain['hard_search_status']=='UNKNOWN_JOINT_SCORE_CAP' and chain['selected'] is not None and chain['finalists'] and chain['repair_unique_score_count']==1
results['chain_cap_finalization']={'status':chain['status'],'hard_search_status':chain['hard_search_status'],'finalists':len(chain['finalists']),'known_candidate_preserved':True}
timeout,fake=make_smoke('partial_timeout_accounting','different_map',partial_timeout=True)
assert fake.calls==2 and len(fake.cache)==2 and timeout['status']=='UNKNOWN_FAILURE' and timeout['selected'] is not None
assert 'repair_unique_score_count' not in timeout and 'raw_text_score_calls' not in timeout and timeout['unique_joint_maps_scored']==0
results['partial_timeout_accounting']={'fake_scorer_successful_calls':fake.calls,'fake_scorer_cache_entries':len(fake.cache),'serialized_raw_call_counter_present':False,'selected_legal_candidate_preserved':timeout['selected'] is not None}
unsat,_=make_smoke('unsat_label','unsat_map',body=(0,0,1))
assert unsat['repair_status']=='COMPLETE' and unsat['hard_search_status']=='COMPLETE' and unsat['status']=='COMPLETE' and unsat['selected'] is None
results['unsat_status_propagation']={'repair_status':unsat['repair_status'],'hard_search_status':unsat['hard_search_status'],'case_status':unsat['status'],'selected':None}
for row in STARTED['pins']:
 p=ROOT/row['path'] if not pathlib.Path(row['path']).is_absolute() else pathlib.Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
record={'status':'RUNNER_REPRODUCTIONS_COMPLETE','source_pin_sha256':STARTED['source_pin_sha256'],'menu_sha256':STARTED['menu_sha256'],'results':results,'scope':'Synthetic runner integration only; no full trial, generated target, actual ciphertext or truth accessed.'}
with (AUD/'COMPLETION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(record,f,indent=2);f.write('\n')
(AUD/'EXECUTION.json').write_text(json.dumps({'status':'EXECUTION_COMPLETE','results':results},indent=2)+'\n',encoding='utf-8')
print(json.dumps(record,indent=2))
