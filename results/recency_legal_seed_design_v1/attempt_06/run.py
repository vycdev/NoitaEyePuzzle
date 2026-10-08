"""Gated synthetic hard-legal recency search. Never opens a target before PASS + GO."""
from datetime import datetime,timezone
import gzip,hashlib,importlib.util,json,math,random,subprocess,sys,time,queue,threading
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
MENU=OUT/'TRIAL_MENU.json';BASE=ROOT/'results/recency_language_trial_v1/baseline.exe';SOFT=ROOT/'results/soft_recency_search_attempt02/soft_recency_anneal.exe';TEXT_EXE=OUT/'contextual_text_scorer.exe'
WEIGHTS={'EN':ROOT/'results/recency_language_trial_v1/case_01.weights.txt','FI':ROOT/'results/recency_language_trial_v1/case_02.weights.txt'}
CTX=ROOT/'results/context_search_trial_v1';LEX=ROOT/'results/lexical_selection_diagnostic_v1';CASES=['EN_725','EN_925','FI_725','FI_925'];SEEDS=[2026100861,2026100862,2026100863,2026100864]
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def review_pass(path):
 p=Path(path)
 if not p.is_absolute():p=(ROOT/p).resolve()
 if not p.exists():raise RuntimeError('Independent review is missing; no STARTED record or target access.')
 d=json.loads(p.read_bytes())
 if d.get('status')!='PASS':raise RuntimeError('Independent review status is not exactly PASS.')
 return p,d
def go_pass(path):
 p=Path(path)
 if not p.is_absolute():p=(ROOT/p).resolve()
 if not p.exists():raise RuntimeError('Explicit root GO file is missing.')
 d=json.loads(p.read_bytes())
 if d.get('status')!='GO':raise RuntimeError('Root GO status is not exactly GO.')
 return p,d
def pincheck(doc):
 for x in doc['pins']:assert sha((ROOT/x['path']).read_bytes())==x['sha256'],x['path']
def start(review_arg,go_arg):
 rp,rv=review_pass(review_arg);gp,gv=go_pass(go_arg)
 if (OUT/'STARTED.json').exists():raise RuntimeError('STARTED already exists; preserve this attempt.')
 frozen=json.loads((OUT/'SOURCE_FREEZE.json').read_bytes());pincheck(frozen);
 rec={'utc':datetime.now(timezone.utc).isoformat(),'status':'FROZEN_REVIEW_PASS_GO_BEFORE_TARGET_ACCESS','pins':frozen['pins']+[{'path':(OUT/'SOURCE_FREEZE.json').relative_to(ROOT).as_posix(),'sha256':sha((OUT/'SOURCE_FREEZE.json').read_bytes())},{'path':MENU.relative_to(ROOT).as_posix(),'sha256':sha(MENU.read_bytes())},{'path':rp.relative_to(ROOT).as_posix(),'sha256':sha(rp.read_bytes())},{'path':gp.relative_to(ROOT).as_posix(),'sha256':sha(gp.read_bytes())}], 'review_path':rp.relative_to(ROOT).as_posix(),'review_sha256':sha(rp.read_bytes()),'go_path':gp.relative_to(ROOT).as_posix(),'go_sha256':sha(gp.read_bytes()),'review_status':rv['status'],'go_status':gv['status'],'truth_access':False}
 save('STARTED.json',rec);print('STARTED_FROZEN_NO_TARGET_READ')
def checked_started():
 s=json.loads((OUT/'STARTED.json').read_bytes());rp,rv=review_pass(s['review_path']);gp,gv=go_pass(s['go_path']);assert sha(rp.read_bytes())==s['review_sha256'] and sha(gp.read_bytes())==s['go_sha256'];pincheck(s);return s
def load_solver_case(cid,raw):
 # Caller must write its exclusive EXECUTION marker before reading raw input bytes.
 d=json.loads(raw);return next(x for x in d['cases'] if x['case_id']==cid)
def gather_maps(x,out):
 if isinstance(x,dict):
  m=x.get('map')
  if isinstance(m,list) and len(m)==83 and all(type(q) is int and 0<=q<83 for q in m):out.append(tuple(m))
  for v in x.values():gather_maps(v,out)
 elif isinstance(x,list):
  for v in x:gather_maps(v,out)
def model_prefix(case):
 lang='en' if case['language']=='EN' else 'fi';alphabet=case['alphabet'];ids={c:i for i,c in enumerate(alphabet)}
 spec=importlib.util.spec_from_file_location('ctx_model_attempt03',OUT/'contextual_model.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 m=mod.load_json(CTX/f'{lang}.ngram.json.gz');old=json.loads((LEX/f'{lang}_token_probabilities.json').read_bytes());wb=mod.wb_class()(m);words,meta=mod.recover_word_distribution(old,wb,alphabet)
 rows=m['counts'];lines=[f'{len(alphabet)} {len(rows)}']
 for r in rows:
  t=r['tokens'];lines.append(str(len(t))+' '+' '.join(map(str,t))+' '+str(r['count']))
 lines.append(str(len(words)))
 for w,q in words.items():lines.append(str(len(w))+' '+' '.join(str(ids[c]) for c in w)+' '+format(q,'.17g'))
 lines.append(str(len(case['ciphertext_bodies'])))
 for b in case['ciphertext_bodies']:lines.append(str(len(b))+' '+' '.join(map(str,b)))
 return ('\n'.join(lines)+'\n'),meta,alphabet
class NativeScorer:
 def __init__(self,case,deadline=None):
  prefix,self.model_meta,self.alphabet=model_prefix(case);self.proc=subprocess.Popen([str(TEXT_EXE),'--server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT);self.proc.stdin.write(prefix);self.proc.stdin.flush();self.cache={};self.calls=0;self.attempted=0;self.deadline=deadline;self.timed_out=False;self.responses=queue.Queue();self.reader=threading.Thread(target=self._read_lines,daemon=True);self.reader.start()
 def _read_lines(self):
  try:
   for line in self.proc.stdout:self.responses.put(line)
  except Exception as e:self.responses.put(e)
  finally:self.responses.put(None)
 def score_batch(self,maps):
  for m in dict.fromkeys(m for m in maps if m not in self.cache):
   if self.deadline is not None and time.monotonic()>=self.deadline:raise RuntimeError('NATIVE_SCORE_TIME_CAP')
   self.attempted+=1
   self.proc.stdin.write(' '.join(map(str,m))+'\n');self.proc.stdin.flush()
   timeout=None if self.deadline is None else max(0.0,self.deadline-time.monotonic())
   try:line=self.responses.get(timeout=timeout)
   except queue.Empty:
    self.timed_out=True;self.proc.kill();raise RuntimeError('NATIVE_SCORE_TIME_CAP')
   if line is None or isinstance(line,Exception):raise RuntimeError('native scorer exited before returning a map score')
   row=json.loads(line);self.cache[m]=row;self.calls+=1
  return {m:self.cache[m]['raw_log_mass'] for m in maps}
 def close(self):
  if self.proc.poll() is None and self.proc.stdin and not self.proc.stdin.closed:self.proc.stdin.close()
  try:rc=self.proc.wait(timeout=10)
  except subprocess.TimeoutExpired:self.proc.kill();rc=self.proc.wait(timeout=5)
  if rc and not self.timed_out:raise RuntimeError(self.proc.stderr.read())
def channel(bodies,m):
 sizes=[0]*83
 for x in m:sizes[x]+=1
 score=0.0
 for b in bodies:
  last=[-1]*83
  for q in b:
   c=m[q];den=sizes[c]-(1 if last[c]>=0 else 0)
   if den<=0 or last[c]==q:return -math.inf
   score-=math.log(den);last[c]=q
 return score
def legal(bodies,m):
 for b in bodies:
  last=[-1]*83
  for q in b:
   c=m[q]
   if last[c]==q:return False
   last[c]=q
 return True
def run_case(cid):
 started=checked_started();ordinal=CASES.index(cid);seed=SEEDS[ordinal]
 # Exclusive marker precedes the first load of generated input bytes.
 prep_result=json.loads((OUT/'PREPARE_RESULT.json').read_bytes());expected_input_sha=prep_result['fixture_sha256']
 marker={'utc':datetime.now(timezone.utc).isoformat(),'case_id':cid,'seed':seed,'menu_sha256':sha(MENU.read_bytes()),'review_sha256':started['review_sha256'],'go_sha256':started['go_sha256'],'expected_input_sha256':expected_input_sha,'input_opened':False,'truth_opened':False}
 with (OUT/f'EXECUTION_{cid}.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(marker,f,indent=2);f.write('\n')
 input_raw=(OUT/'SOLVER_INPUT.json').read_bytes();assert sha(input_raw)==expected_input_sha
 save(f'INPUT_OPEN_{cid}.json',{'case_id':cid,'input_sha256':sha(input_raw),'expected_sha256':expected_input_sha,'execution_marker_sha256':sha((OUT/f'EXECUTION_{cid}.json').read_bytes()),'truth_opened':False})
 case=load_solver_case(cid,input_raw);A=len(case['alphabet']);bodies=case['ciphertext_bodies'];weights=WEIGHTS[case['language']].read_text(encoding='ascii')
 payload=(f'HOMOPHONIC_ANNEAL_V1\n{A}\n{seed} 12 200000\n20 0.05 0.2\n'+weights+'8 0\n'+''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in bodies)).encode('ascii')
 records={};allmaps=[];map_sources={};tcase=time.monotonic()
 for method,exe in [('baseline',BASE),('soft',SOFT)]:
  t=time.monotonic();status='UNKNOWN';raw=b'';err='';obj=None
  try:
   p=subprocess.run([str(exe)],input=payload,capture_output=True,timeout=60,cwd=ROOT);raw=p.stdout;err=p.stderr.decode(errors='replace');status='COMPLETE' if p.returncode==0 else 'UNKNOWN_EXECUTION_ERROR'
   if status=='COMPLETE':
    obj=json.loads(raw);local=[];gather_maps(obj,local)
    for m in local:allmaps.append(m);map_sources.setdefault(tuple(m),set()).add(method)
  except subprocess.TimeoutExpired as e:raw=e.stdout or b'';err=(e.stderr or b'').decode(errors='replace');status='UNKNOWN_TIME_CAP'
  with (OUT/f'{method}_{cid}.stdout').open('xb') as f:f.write(raw)
  row={'status':status,'method':method,'case_id':cid,'seed':seed,'returncode':None if obj is None else 0,'elapsed_seconds':time.monotonic()-t,'stdin_sha256':sha(payload),'stdout_sha256':sha(raw),'stderr':err}
  if obj is not None:row['candidate']=obj
  save(f'{method}_{cid}.json',row);records[method]=row
 maps=sorted(set(allmaps));deadline=time.monotonic()+300;scorer=NativeScorer(case,deadline);repair_results=[];chosen=[];repair_budget=20000;repair_calls=0;cap_hit=False;repair_time_hit=False;joint_time_hit=False
 from merge_repair import components,repair_beam,hard_legal_anneal
 ranked=[];repair_results=[];search_records=[];joint_cache={};repair_status='UNKNOWN';search_status='UNKNOWN';finalists=[]
 try:
  if time.monotonic()>=deadline:raise RuntimeError('SHARED_REPAIR_TIME_CAP')
  fallback=tuple([0]*83);seed_scores=scorer.score_batch([fallback]);repair_calls=1
  if legal(bodies,fallback):chosen.append((fallback,fallback,seed_scores[fallback]))
  new_maps=[m for m in maps if m not in scorer.cache]
  if len(new_maps)>repair_budget-repair_calls:cap_hit=True;new_maps=[]
  if new_maps:
   before=set(scorer.cache)
   try:seed_scores.update(scorer.score_batch(new_maps))
   finally:repair_calls+=len(set(scorer.cache)-before)
  ranked=sorted(maps,key=lambda m:(-seed_scores[m],m))[:8] if not cap_hit else []
  for m in maps:
   if m in scorer.cache and legal(bodies,m) and m not in {z[0] for z in chosen}:chosen.append((m,m,scorer.cache[m]['raw_log_mass']))
  if cap_hit:repair_results.append({'status':'UNKNOWN_SHARED_SCORE_CAP','candidate_maps_unranked':len(maps)})
  def shared_batch(ms):
   nonlocal repair_calls,cap_hit,repair_time_hit
   new=set(ms)-set(scorer.cache)
   if time.monotonic()>=deadline:repair_time_hit=True;raise RuntimeError('SHARED_REPAIR_TIME_CAP')
   if repair_calls+len(new)>repair_budget:cap_hit=True;raise RuntimeError('SHARED_REPAIR_SCORE_CAP')
   before=set(scorer.cache)
   try:out=scorer.score_batch(ms)
   except RuntimeError as e:
    if str(e)=='NATIVE_SCORE_TIME_CAP':repair_time_hit=True;raise RuntimeError('SHARED_REPAIR_TIME_CAP')
    raise
   finally:
    # A native batch is sequential and may cache some rows before its deadline.
    # Account for exactly those rows even when the batch raises.
    repair_calls+=len(set(scorer.cache)-before)
   return out
  for rank,initial in enumerate(ranked):
   try:r=repair_beam(bodies,initial,A,lambda m:shared_batch([m])[m],beam_width=128,node_cap=repair_budget,top_k=16,batch_text_score=shared_batch)
   except RuntimeError as e:
    if str(e) not in ('SHARED_REPAIR_SCORE_CAP','SHARED_REPAIR_TIME_CAP'):raise
    repair_results.append({'status':'UNKNOWN_'+str(e),'initial_map':list(initial),'rank':rank});break
   repair_results.append({'status':r['status'],'initial_map':list(initial),'result':r})
   for x in r.get('legal_repairs',[]):
    mm=tuple(x['map'])
    if legal(bodies,mm) and mm not in {z[0] for z in chosen}:chosen.append((mm,initial,x['text_score']))
  if repair_time_hit:repair_status='UNKNOWN_TIME_CAP'
  elif cap_hit:repair_status='UNKNOWN_SHARED_SCORE_CAP'
  else:repair_status='COMPLETE'
  # Rank legal starts by the exact fixed joint objective. No target/truth access.
  joint_cap=200000;search_records=[];search_status='UNKNOWN_TIME_CAP' if repair_status=='UNKNOWN_TIME_CAP' else ('UNKNOWN_SHARED_SCORE_CAP' if repair_status=='UNKNOWN_SHARED_SCORE_CAP' else 'COMPLETE')
  def joint_score(m):
   nonlocal joint_time_hit
   if m not in joint_cache:
    if len(joint_cache)>=joint_cap:return None
    if m in scorer.cache:raw=scorer.cache[m]['raw_log_mass']
    elif time.monotonic()>=deadline:joint_time_hit=True;return None
    else:
     try:raw=scorer.score_batch([m])[m]
     except RuntimeError as e:
      if str(e)=='NATIVE_SCORE_TIME_CAP':joint_time_hit=True;return None
      raise
    joint_cache[m]=raw+channel(bodies,m)
   return joint_cache[m]
  for m,origin,_raw in chosen:joint_score(m)
  if joint_time_hit:search_status='UNKNOWN_TIME_CAP'
  elif any(z[0] not in joint_cache for z in chosen) and search_status=='COMPLETE':search_status='UNKNOWN_JOINT_SCORE_CAP'
  available=sorted([z for z in chosen if z[0] in joint_cache],key=lambda z:(-joint_cache[z[0]],z[0]))[:8]
  starts=[available[i%len(available)] for i in range(8)] if available else []
  for i,(start,origin,_raw) in enumerate(starts):
   if search_status!='COMPLETE':break
   if time.monotonic()>=deadline:search_status='UNKNOWN_TIME_CAP';break
   try:
    result=hard_legal_anneal(bodies,[start],A,joint_score,chain_seeds=[seed+1000003*(i+1)],origin_maps=[origin],proposals_per_chain=25000,t0=4.0,t1=0.05,score_cap=200000,deadline=deadline)
   except RuntimeError as e:
    if str(e)!='SHARED_JOINT_SCORE_CAP':raise
    search_status='UNKNOWN_JOINT_SCORE_CAP';search_records.append({'status':search_status,'chain_index':i});break
   search_records.append({'status':result['status'],'chain_index':i,'result':result})
   if result['status']=='UNKNOWN_TIME_CAP' or joint_time_hit:search_status='UNKNOWN_TIME_CAP';break
   if result['status']=='UNKNOWN_SCORE_CAP':search_status='UNKNOWN_JOINT_SCORE_CAP';break
  final_maps={}
  for m,origin,xscore in chosen:
   if m not in joint_cache:continue
   final_maps[m]={'map':list(m),'source_map':list(origin),'text_score':scorer.cache[m]['raw_log_mass'],'joint_score':joint_cache[m],'stage':'repair'}
  for chain in search_records:
   rows=chain.get('result',{}).get('best_legal_maps',[])+chain.get('result',{}).get('chain_best_maps',[])
   for row in rows:
    m=tuple(row['map'])
    if m not in joint_cache:continue
    final_maps[m]={'map':list(m),'source_map':None,'text_score':scorer.cache[m]['raw_log_mass'],'joint_score':joint_cache[m],'stage':'hard_legal_search','chain_index':chain['chain_index']}
  finalists=sorted(final_maps.values(),key=lambda x:(-x['joint_score'],x['map']))[:16]
  for row in finalists:
   m=tuple(row['map']);native=scorer.cache[m];row['body_log_masses']=native['body_log_masses'];row['body_texts']=[[case['alphabet'][m[q]] for q in b] for b in bodies]
  best=finalists[0] if finalists else None
  frontend_map_rows=[]
  for m in maps:
   raw=seed_scores.get(m)
   islegal=legal(bodies,m)
   frontend_map_rows.append({'map':list(m),'text_score':raw,'legal':islegal,'recency_log_probability':channel(bodies,m) if islegal else None,'joint_objective':raw+channel(bodies,m) if islegal and raw is not None else None,'emitted_by':sorted(map_sources.get(m,set())),'score_status':'SCORED' if raw is not None else 'UNKNOWN_SCORE_CAP','joint_objective_status':'SCORED' if islegal and raw is not None else ('ILLEGAL' if not islegal else 'UNKNOWN_SCORE_CAP')})
  adjacent_repeat=any(a==b for body in bodies for a,b in zip(body,body[1:]))
  overall_status='UNSAT_INPUT' if adjacent_repeat else ('UNKNOWN_NO_FINALIST' if best is None else ('COMPLETE' if repair_status=='COMPLETE' and search_status=='COMPLETE' else 'UNKNOWN'))
  case_result={'status':overall_status,'case_id':cid,'seed':seed,'frontend':{k:v['status'] for k,v in records.items()},'raw_frontend_map_count':len(maps),'frontend_maps':frontend_map_rows,'initially_illegal_seed_count':sum(not legal(bodies,m) for m in ranked),'frontend_illegal_map_count':sum(not legal(bodies,m) for m in maps),'ranked_seed_maps':[list(m) for m in ranked],'repair_status':repair_status,'repair_unique_score_count':repair_calls,'raw_text_score_calls':scorer.calls,'raw_text_score_attempted':scorer.attempted,'raw_text_score_cache_size':len(scorer.cache),'repairs_reaching_legal':sum(bool(x.get('result',{}).get('legal_repairs')) for x in repair_results),'initially_illegal_repaired_to_legal_count':sum((not legal(bodies,tuple(x['initial_map']))) and bool(x.get('result',{}).get('legal_repairs')) for x in repair_results if 'initial_map' in x),'unique_legal_repair_count':len({tuple(y['map']) for x in repair_results for y in x.get('result',{}).get('legal_repairs',[])}),'unique_legal_candidate_count':len(chosen),'repair_results':repair_results,'hard_search_status':search_status,'hard_search_records':search_records,'unique_joint_maps_scored':len(joint_cache),'finalists':finalists,'selected':best,'elapsed_seconds':time.monotonic()-tcase,'native_model_metadata':scorer.model_meta,'truth_opened':False}
  save(f'CASE_RESULT_{cid}.json',case_result)
  completion={'status':case_result['status'],'case_id':cid,'repair_status':repair_status,'hard_search_status':search_status,'raw_text_score_calls':scorer.calls,'raw_text_score_attempted':scorer.attempted,'raw_text_score_cache_size':len(scorer.cache),'preserved_legal_finalist_count':len(finalists),'elapsed_seconds':time.monotonic()-tcase,'truth_opened':False}
  save(f'CASE_COMPLETION_{cid}.json',completion);print(json.dumps({'case_id':cid,'status':completion['status'],'repair_status':repair_status,'hard_search_status':search_status,'selected':best is not None}))
 except (RuntimeError,ValueError,OSError,subprocess.SubprocessError) as e:
  for m,origin,_ in chosen:
   if m in scorer.cache and legal(bodies,m):
    obj={'map':list(m),'source_map':list(origin),'text_score':scorer.cache[m]['raw_log_mass'],'joint_score':scorer.cache[m]['raw_log_mass']+channel(bodies,m),'stage':'known_legal_partial'}
    obj['body_log_masses']=scorer.cache[m]['body_log_masses'];obj['body_texts']=[[case['alphabet'][m[q]] for q in b] for b in bodies];finalists.append(obj)
  finalists=sorted({tuple(x['map']):x for x in finalists}.values(),key=lambda x:(-x['joint_score'],x['map']))[:16]
  selected=finalists[0] if finalists else None
  adjacent_repeat=any(a==b for body in bodies for a,b in zip(body,body[1:]))
  failure_status='UNSAT_INPUT' if adjacent_repeat else ('UNKNOWN_NO_FINALIST' if selected is None else 'UNKNOWN_FAILURE')
  failure={'status':failure_status,'case_id':cid,'seed':seed,'error_type':type(e).__name__,'error':str(e),'frontend':{k:v['status'] for k,v in records.items()},'ranked_seed_maps':[list(m) for m in ranked],'repair_results':repair_results,'hard_search_records':search_records,'unique_joint_maps_scored':len(joint_cache),'repair_unique_score_count':repair_calls,'raw_text_score_calls':scorer.calls,'raw_text_score_attempted':scorer.attempted,'raw_text_score_cache_size':len(scorer.cache),'preserved_legal_finalist_count':len(finalists),'finalists':finalists,'selected':selected,'elapsed_seconds':time.monotonic()-tcase,'truth_opened':False}
  save(f'CASE_RESULT_{cid}.json',failure);save(f'CASE_COMPLETION_{cid}.json',{'status':failure_status,'case_id':cid,'failure':failure['error_type']+': '+failure['error'],'raw_text_score_calls':scorer.calls,'raw_text_score_attempted':scorer.attempted,'raw_text_score_cache_size':len(scorer.cache),'repair_unique_score_count':repair_calls,'preserved_legal_finalist_count':len(finalists),'truth_opened':False});print(json.dumps({'case_id':cid,'status':failure_status,'error':failure['error']}))
 finally:scorer.close()
def select_all():
 started=checked_started();rows=[]
 for cid in CASES:
  p=OUT/f'CASE_RESULT_{cid}.json';c=json.loads(p.read_bytes()) if p.exists() else None
  chosen=None if c is None else c.get('selected')
  rows.append({'case_id':cid,'status':'SELECTED' if chosen else 'UNKNOWN_NO_FINALIST','selected':chosen,'case_result_sha256':None if c is None else sha(p.read_bytes()),'finalist_count':0 if c is None else len(c.get('finalists',[])),'finalists_sha256':None if c is None else sha(json.dumps(c.get('finalists',[]),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')),'selected_map_sha256':None if chosen is None else sha(json.dumps(chosen['map'],separators=(',',':')).encode('ascii')),'completion':None if c is None else {k:c.get(k) for k in ('status','repair_status','hard_search_status')},'seed':SEEDS[CASES.index(cid)]})
 status='FROZEN_BEFORE_TRUTH_ACCESS' if all(x['status']=='SELECTED' for x in rows) else 'FROZEN_WITH_UNKNOWN_CASES'
 selection={'status':status,'cases':rows,'source_freeze_sha256':sha((OUT/'SOURCE_FREEZE.json').read_bytes()),'started_sha256':sha((OUT/'STARTED.json').read_bytes()),'review_sha256':started['review_sha256'],'go_sha256':started['go_sha256'],'truth_access':False,'selection_rule':'Highest fixed joint objective, then lexicographically smallest integer map','objective':'Raw contextual boundary mass across eight reset bodies plus uniform depth-one recency channel log probability, coefficient 1; no fitted weights.'}
 save('SELECTION.json',selection)
 save('SELECTION_FREEZE.json',{'status':'FROZEN','selection_sha256':sha((OUT/'SELECTION.json').read_bytes()),'selection_case_count':len(rows),'truth_access':False,'started_sha256':sha((OUT/'STARTED.json').read_bytes())})
 print(json.dumps({'status':status,'selected_cases':sum(x['status']=='SELECTED' for x in rows)}))
def main():
 if len(sys.argv)<2:raise SystemExit('usage: run.py start REVIEW GO | run CASE_ID | select')
 if sys.argv[1]=='start':start(sys.argv[2],sys.argv[3])
 elif sys.argv[1]=='run':run_case(sys.argv[2])
 elif sys.argv[1]=='select':select_all()
 else:raise SystemExit('usage: run.py start REVIEW GO | run CASE_ID | select')
if __name__=='__main__':main()
