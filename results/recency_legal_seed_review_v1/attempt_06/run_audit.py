import hashlib,importlib.util,itertools,json,math,pathlib,random,sys,time,types
ROOT=pathlib.Path.cwd(); AUD=pathlib.Path(__file__).resolve().parent
STARTED=json.loads((AUD/'STARTED.json').read_text(encoding='utf-8-sig'))
with (AUD/'EXECUTION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump({'status':'EXECUTION_STARTED_AFTER_EXCLUSIVE_START_RECORD','source_pin_sha256':STARTED['source_pin_sha256'],'menu_sha256':STARTED['menu_sha256']},f,indent=2);f.write('\n')
for row in STARTED['pins']:
 p=ROOT/row['path'] if not pathlib.Path(row['path']).is_absolute() else pathlib.Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
import subprocess
sys.path.insert(0,str(ROOT/'results/recency_legal_seed_design_v1/attempt_03'))
import merge_repair as kernel
run_path=ROOT/'results/recency_legal_seed_design_v1/attempt_03/run.py'
spec=importlib.util.spec_from_file_location('pinned_runner_v3',run_path);runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
runner.TEXT_EXE=str(ROOT/'results/recency_legal_seed_design_v1/attempt_03/contextual_text_scorer.exe')
counts={'existing_model_score_checks':0,'runner_scenarios':0}
# Use the existing frozen Python contextual model as the independent raw boundary-mass reference.
ctxpath=ROOT/'results/recency_legal_seed_design_v1/attempt_03/contextual_model.py'
cspec=importlib.util.spec_from_file_location('pinned_contextual_model',ctxpath);ctx=importlib.util.module_from_spec(cspec);cspec.loader.exec_module(ctx)
reference,wordmeta=ctx.load_context_model('en')
word=max((w for w in reference.word_probabilities if 2<=len(w)<=8),key=lambda w:(reference.word_probabilities[w],-len(w)))
texts=[word,'THE','TTE']
bodyrows=[list(range(20,20+len(word))),[0,1,2],[3,3,4]]
real_case={'language':'EN','alphabet':reference.alphabet,'ciphertext_bodies':bodyrows}
map0=[reference.alphabet.index('A')]*83
for i,ch in enumerate(word):map0[20+i]=reference.alphabet.index(ch)
for i,ch in enumerate('THE'):map0[i]=reference.alphabet.index(ch)
map0[3]=reference.alphabet.index('T');map0[4]=reference.alphabet.index('E');map0=tuple(map0)
scorer=runner.NativeScorer(real_case,deadline=time.monotonic()+55)
try:
    score=scorer.score_batch([map0])[map0]
    row=scorer.cache[map0]
    expected=[reference.score(word),reference.score('THE'),reference.score('TTE')]
    assert len(row['body_log_masses'])==3
    maxerr=0.0
    for got,want in zip(row['body_log_masses'],expected):
        err=abs(got-want);maxerr=max(maxerr,err);assert err<2e-10,(got,want)
        counts['existing_model_score_checks']+=1
    assert abs(score-sum(expected))<2e-10
    assert not runner.legal(bodyrows,map0) and math.isfinite(score),'illegal map must remain raw-text scoreable'
finally:scorer.close()
# A native scorer request after the absolute deadline is rejected before write.
late=runner.NativeScorer({'language':'EN','alphabet':reference.alphabet,'ciphertext_bodies':[[0,1]]},deadline=time.monotonic()-1)
try:
    try:late.score_batch([tuple([0]*83)])
    except RuntimeError as e:assert str(e)=='NATIVE_SCORE_TIME_CAP'
    else:raise AssertionError('expired native deadline ignored')
finally:late.close()
# True bounded hard-legal kernel control: one allowed score then an unknown cap; retain chain best.
start=(0,)*83
limited=kernel.hard_legal_anneal([[0,1,2]],[start],3,lambda m:sum((i+1)*x for i,x in enumerate(m)),chain_seeds=[4],origin_maps=[start],proposals_per_chain=3,score_cap=1)
assert limited['status']=='UNKNOWN_SCORE_CAP' and limited['chain_best_maps'] and tuple(limited['chain_best_maps'][0]['map'])==start
# Small native model prefix reused only for the run_case integration smoke.
menu=json.loads((AUD/'MENU.json').read_text(encoding='utf-8-sig'));cfg=menu['tiny_text_model'];alphabet=cfg['alphabet'];A=len(alphabet)
records=[((q,),n) for q,n in cfg['unigrams']]+[(tuple(t),n) for t,n in cfg['ngrams']]
words=[(tuple(w),float(q)) for w,q in cfg['words']]
bs=cfg['bodies'];lines=[f'{A} {len(records)}']
for t,n in records:lines.append(str(len(t))+' '+' '.join(map(str,t))+' '+str(n))
lines.append(str(len(words)))
for w,q in words:lines.append(str(len(w))+' '+' '.join(map(str,w))+' '+format(q,'.17g'))
lines.append(str(len(bs)))
for b in bs:lines.append(str(len(b))+' '+' '.join(map(str,b)))
prefix='\n'.join(lines)+'\n'
def b4(x):
 m=[0]*83
 for i in range(8):m[i]=x%4;x//=4
 return tuple(m)
def make_smoke(name,mode,partial_timeout=False,chain_cap=False):
 d=AUD/'runner_smoke'/name;d.mkdir(parents=True,exist_ok=False)
 case={'case_id':'EN_725','language':'EN','alphabet':alphabet,'ciphertext_bodies':[[0,1,2]]}
 raw=json.dumps({'cases':[case]}).encode();(d/'SOLVER_INPUT.json').write_bytes(raw)
 (d/'PREPARE_RESULT.json').write_text(json.dumps({'fixture_sha256':hashlib.sha256(raw).hexdigest()}),encoding='utf-8')
 (d/'TRIAL_MENU.json').write_text('{"synthetic":true}\n',encoding='utf-8')
 weights=d/'weights.txt';weights.write_text('0\n',encoding='ascii')
 sp=importlib.util.spec_from_file_location('runner_'+name,run_path);sm=importlib.util.module_from_spec(sp);sp.loader.exec_module(sm)
 sm.OUT=d;sm.MENU=d/'TRIAL_MENU.json';sm.CASES=['EN_725'];sm.SEEDS=[2026100861];sm.BASE='synthetic-base';sm.SOFT='synthetic-soft';sm.WEIGHTS={'EN':weights};sm.TEXT_EXE=runner.TEXT_EXE
 sm.checked_started=lambda:{'review_sha256':'synthetic-review','go_sha256':'synthetic-go'}
 sm.model_prefix=lambda c:(prefix,{'fixture':'tiny independent model'},alphabet)
 old_run=subprocess.run
 subprocess.run=lambda *a,**k:types.SimpleNamespace(returncode=0,stdout=b'{"fixture":true}',stderr=b'')
 if partial_timeout:
  instances=[]
  class PartialTimeoutScorer:
   def __init__(self,case,deadline=None):self.cache={};self.calls=0;self.n=0;self.timed_out=False;instances.append(self)
   def score_batch(self,maps):
    self.n+=1;out={}
    for m in dict.fromkeys(maps):
     self.calls+=1;self.cache[m]={'raw_log_mass':float(self.calls),'body_log_masses':[float(self.calls)]};out[m]=float(self.calls)
     if self.n==2:raise RuntimeError('NATIVE_SCORE_TIME_CAP')
    return out
   def close(self):pass
  sm.NativeScorer=PartialTimeoutScorer
 else:instances=[]
 def gather(obj,out):
  if mode=='over_budget':out.extend(b4(i) for i in range(1,20002))
  elif mode=='one_map':out.append(tuple([0]*83))
  elif mode=='different_map':out.append(b4(1))
 sm.gather_maps=gather
 if chain_cap:
  def cap_anneal(bodies,seed_maps,vocab,score,**kwargs):
   m=seed_maps[0];v=score(m);row={'map':list(m),'joint_score':v,'chain_seed':kwargs['chain_seeds'][0],'final_score':v}
   return {'status':'UNKNOWN_SCORE_CAP','best_legal_maps':[row],'chain_best_maps':[row],'accepted_moves':0,'attempted_moves':1,'unique_maps_scored':1,'time_cap_hit':False}
  kernel.hard_legal_anneal=cap_anneal
 try:
  sm.run_case('EN_725')
 finally:
  subprocess.run=old_run
  kernel.hard_legal_anneal=kernel.hard_legal_anneal if not chain_cap else limited.__class__ if False else kernel.hard_legal_anneal
  # Restore real callable after the injected case below at module-level by re-importing from preserved reference.
  if chain_cap:
   import importlib
   spec0=importlib.util.spec_from_file_location('restore_kernel',ROOT/'results/recency_legal_seed_design_v1/attempt_03/merge_repair.py');km=importlib.util.module_from_spec(spec0);spec0.loader.exec_module(km);kernel.hard_legal_anneal=km.hard_legal_anneal
 result=json.loads((d/'CASE_RESULT_EN_725.json').read_text(encoding='utf-8'))
 return result,(instances[0] if instances else None)
# Case-wide raw score-cap path: oversized frontend candidate set, one fallback raw score only.
cap_result,_=make_smoke('shared_raw_cap','over_budget')
assert cap_result['status']=='UNKNOWN' and cap_result['repair_status']=='UNKNOWN_SHARED_SCORE_CAP'
assert cap_result['repair_unique_score_count']==1 and cap_result['selected'] is not None
counts['runner_scenarios']+=1
# Normal repair completion then bounded chain cap: all known candidates must survive finalization.
chain_result,_=make_smoke('chain_cap_finalize','one_map',chain_cap=True)
assert chain_result['status']=='UNKNOWN' and chain_result['hard_search_status']=='UNKNOWN_JOINT_SCORE_CAP'
assert chain_result['selected'] is not None and chain_result['finalists'] and chain_result['repair_unique_score_count']==1
counts['runner_scenarios']+=1
# Mid-batch native timeout reproducer: successful rows land in scorer.cache before exception; report lacks their count.
timeout_result,fake=make_smoke('partial_timeout_accounting','different_map',partial_timeout=True)
assert fake.calls==2 and len(fake.cache)==2
assert timeout_result['status']=='UNKNOWN_FAILURE' and timeout_result['selected'] is not None
assert 'repair_unique_score_count' not in timeout_result and 'raw_text_score_calls' not in timeout_result
assert timeout_result['unique_joint_maps_scored']==0
counts['runner_scenarios']+=1
# Full source recheck.
for row in STARTED['pins']:
 p=ROOT/row['path'] if not pathlib.Path(row['path']).is_absolute() else pathlib.Path(row['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
record={'status':'PASS_WITH_FROZEN_ATTEMPT03_RUNNER_DEFECT','source_pin_sha256':STARTED['source_pin_sha256'],'menu_sha256':STARTED['menu_sha256'],'counts':counts,'existing_en_model_word_types':wordmeta['word_types'],'existing_word_fixture':word,'max_native_vs_existing_model_abs_error':maxerr,'attempt05_checkpoint':'5000-map pipe control and tiny oracle controls passed; not repeated','confirmed_runner_defects':['mid-batch native timeout output omits successful raw score-call/cache count','timeout failure preserves a known legal fallback finalist','shared score-cap preserves all-one fallback and reports one raw evaluation','chain score-cap finalization preserves known legal finalist','UNSAT_INPUT is not propagated by run_case; repair_status/search_status can be COMPLETE with selected null'],'scope':'Synthetic-only audit of frozen attempt_03, including independent tiny controls, existing EN model boundary-mass comparison, and runner error/finalization smokes. No full trial, target, actual ciphertext or truth accessed.'}
with (AUD/'COMPLETION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
(AUD/'EXECUTION.json').write_text(json.dumps({'status':'EXECUTION_COMPLETE','counts':counts,'max_native_vs_existing_model_abs_error':maxerr},indent=2)+'\n',encoding='utf-8')
print(json.dumps(record,ensure_ascii=False,indent=2))
