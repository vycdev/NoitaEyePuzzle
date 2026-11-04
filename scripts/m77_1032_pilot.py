"""Frozen four-case puzzle power study, with separate ordinary-source diagnostics."""
from m77_1032_source import *

def freeze():
 clock('stage3_freeze_before');assert read(R/'CONTROLS1032.json')['status']=='PASS'and read(R/'NULL_FULL18_PREFLIGHT1032.json')['status']=='PASS'
 for a in [27,30]:table('BASE',83,a)
 files=['m77_1032_common.py','m77_1032_models.py','m77_1032_source.py','m77_1032_source.cpp','m77_1032_pilot.py','hy1019_engine.cpp','m76_1025_null.cpp','a27_eye947_detect759.cpp']
 books=[b for b in read(ROOT/'results/marathon76_1025_20261104/RESERVATIONS1025.json')['new_books']if b['role']=='pilot']
 write(R/'PILOT_FREEZE1032.json',dict(status='FROZEN_BEFORE_FOUR_CASE_COHORT',utc=dt.datetime.now(dt.timezone.utc).isoformat(),candidates=MODELS,cases_per_candidate=4,books=books,source_seeds='1032100000+100*candidate_index+i',key_seeds='1032200000+100*candidate_index+i',null_seeds='1032300000+100*candidate_index+i',search_seeds='1032400000+100*candidate_index+i',source_construction=dict(width=131072,cap_seconds=60,local_pairs=12,law='Use the public-window36fork/18copied34-letter source, then supplied-key source-only mask conditioning. Keep original24-letter common prose prefix. Require the full98-bit E1/W1 equality mask from959 metadata, all36forks, all18 shifted blocks, all83labels and no doubles. Disclose every changed source coordinate. One attempt per fixed case, no redraw, no wider followup.'),diagnostic_fallback='A failed bounded source construction is NOT a valid required-structure plant. For that same case only, decode its original ordinary public-window source and one matched null as a diagnostic, with zero owner-power credit. This separate finite decode test shows whether changing a rule kills even correct cribs on synthetic parents/nulls; it cannot admit a gate. No replacement positive is counted.',consumer=dict(binary=pin(G/'engine'),portfolio='P1 ANNEAL12seconds then LDS48seconds unless a complete witness was already returned; first witness; all A² keywords and free naming;151 correct opening letters; no whole text or key given',witness_limit=1,null_rule='All four null calls must finish EMPTY, zero physical witnesses, for admission; UNKNOWN is unresolved, never rejection.',baseline='Same correct151-letter crib and each matched parent/null under unmodified A4, one second exact search arm0; any cap unresolved. Diagnostic only, not the candidate solver.',owner_success='At least3/4 REQUIRED-STRUCTURE cases:>=98% correct source text, every difference certified by two complete legal keys for exactly the same ciphertext, all nine bodies re-encrypt exactly; all four matched nulls exhaust empty. Exact text is the trivial class. Ordinary-source fallback successes get zero owner-power credit.'),negative_readability='Zero legal returned null keys is stricter than a language threshold; any returned key blocks admission.',sealing='All candidate and baseline outputs sealed for the entire cohort before evaluator answer-file reads. Procedural separation within one executor; no OS/human independence claimed.',implementation={s:sha(ROOT/'scripts'/s)for s in files},source_binary=pin(G/'source'),null_binary=pin(G/'null1032.dylib'),tables=[pin(G/f'{m}_N83_A{a}_normal.actions')for m in MODELS+['BASE']for a in[27,30]],research_stop_minutes=150))
 clock('stage3_frozen')

def generate():
 f=read(R/'PILOT_FREEZE1032.json');assert (R/'PILOT_PUSHED1032.json').exists();jobs=[];sources=[]
 for j,model in enumerate(MODELS):
  for i,b in enumerate(f['books']):
   clock('pilot_source_before',model=model,case=i);a=b['A'];base,source=plant_text(b['book'],a,1032100000+100*j+i);rng=random.Random(1032200000+100*j+i);q=list(range(83));rng.shuffle(q);w=[rng.randrange(a),rng.randrange(a),0,0]
   text,construction=condition(f'pilot_{model}_{i}',model,a,base,w,width=131072,cap=60);required=text is not None
   if text is None:text=base
   ct=physical(model,83,a,w,q,text=text)[1];checks=invariants(text,ct)
   if required:assert all(checks.values()),('SOURCE_CONSTRUCTION_FAULT',model,i,checks)
   assert all(v for k,v in checks.items()if k!='full_e1_w1_mask')
   null,cert=make_null(ct,1032300000+100*j+i);assert all(cert['checks'].values())
   assert all(pattern(null[u][s:s+n])==pattern(null[v][t:t+n])for u,s,v,t,n in COPIES)
   answer=G/f'answers/pilot_{model}_{i}.json';write(answer,dict(model=model,A=a,text=text,w=w,q=q,source=source,original_text=base,required_structure=required,checks=checks,construction=construction))
   cp=G/f'inputs/pilot_{model}_{i}_null_certificate.json';write(cp,cert)
   for kind,cipher in [('plant',ct),('null',null)]:
    name=f'pilot_{model}_{i}_{kind}';p=packet(cipher,[row[:n]for row,n in zip(text,SHAPE)],a,cap=60,limit=1,seed=1032400000+100*j+i)
    path=G/f'inputs/{name}.json';write(path,p);jobs.append(dict(name=name,model=model,case=i,A=a,kind=kind,path=str(path),sha256=sha(path),answer=str(answer),answer_sha256=sha(answer),required_structure=required))
   sources.append(dict(model=model,case=i,A=a,required_structure=required,checks=checks,construction=construction,null_certificate=pin(cp),answer=pin(answer)))
 write(R/'PILOT_INPUT_SEAL1032.json',dict(before_any_solver_call=True,jobs=jobs,sources=sources));clock('pilot_inputs_sealed',required_structures=sum(s['required_structure']for s in sources),total_cases=8)

def portfolio(job):
 p=read(job['path']);stages=[];hs=[]
 for arm,cap in [(2,12),(1,48)]:
  d=dict(p,arm=arm,cap=cap);h,s=call(job['name']+f'_arm{arm}',job['model'],d,lm=True);stages.append(s);hs+=h
  if hs:break
 return dict(**job,stages=stages,witnesses=hs,status='KEY'if hs else'EMPTY'if stages[-1]['status']=='EMPTY'else'UNKNOWN')

def run():
 clock('stage3_pilot_before');f=read(R/'PILOT_FREEZE1032.json');assert all(sha(ROOT/'scripts'/s)==h for s,h in f['implementation'].items());assert sha(G/'engine')==f['consumer']['binary']['sha256']
 generate();jobs=read(R/'PILOT_INPUT_SEAL1032.json')['jobs'];records=[]
 # Nulls first is fixed before outcomes. Complete exactly this cohort, with
 # no recovery-driven redraw or larger followup even if it cannot separate.
 for kind in ['null','plant']:
  for job in jobs:
   if job['kind']!=kind:continue
   records.append(portfolio(job));write(G/'pilot_progress.json',records)
 write(R/'PILOT_OUTPUT_SEAL1032.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_answer_file_grading=True,outputs=[s['output']for r in records for s in r['stages']]))
 baselines=[]
 for job in jobs:
  p=read(job['path']);hs,rec=call(job['name']+'_BASE', 'BASE',dict(p,cap=1,arm=0),lm=False);baselines.append(dict(model=job['model'],case=job['case'],kind=job['kind'],witnesses=hs,call=rec))
 write(R/'BASELINE_OUTPUT_SEAL1032.json',dict(before_answer_file_grading=True,outputs=[r['call']['output']for r in baselines]))
 for r in records:
  assert sha(r['answer'])==r['answer_sha256']
  if r['kind']=='plant':
   ans=read(r['answer']);p=read(r['path']);gr=grade(r['model'],r['A'],p['ct'],r['witnesses'][0]['keyword'],r['witnesses'][0]['q'],ans)if r['witnesses']else dict(correct=0,total=1027,certified=False,owner_pass=False)
   r['grade']=gr;r['required_owner_pass']=r['required_structure']and gr['owner_pass']
  else:r['null_empty']=r['status']=='EMPTY'and not r['witnesses']
 summaries=[]
 for model in MODELS:
  pos=[r for r in records if r['model']==model and r['kind']=='plant'];neg=[r for r in records if r['model']==model and r['kind']=='null'];base=[r for r in baselines if r['model']==model]
  admitted=sum(r['required_owner_pass']for r in pos)>=3 and all(r['null_empty']for r in neg)
  summaries.append(dict(model=model,required_structures=sum(r['required_structure']for r in pos),required_owner_passes=sum(r['required_owner_pass']for r in pos),diagnostic_owner_grades=sum(r['grade']['owner_pass']for r in pos),positive_calls=4,null_calls=4,null_empty=sum(r['null_empty']for r in neg),null_keys=sum(len(r['witnesses'])for r in neg),unresolved=sum(r['status']=='UNKNOWN'for r in pos+neg),baseline_empty=sum(r['call']['status']=='EMPTY'for r in base),baseline_keys=sum(len(r['witnesses'])for r in base),baseline_unresolved=sum(r['call']['status']=='UNKNOWN'for r in base),status='PASS'if admitted else'FAILED_REQUIRED_STRUCTURE_OR_RECOVERY_POWER'))
 write(R/'PILOT1032.json',dict(status='COMPLETE',sample_size_per_candidate=4,required_owner_rule_unchanged=True,summaries=summaries,records=records,baselines=baselines,interpretation='A BEAM_EMPTY source construction is an unresolved bounded source search, not rejection of the puzzle model. Ordinary diagnostic successes never substitute for the required full-mask cases. Caps never reject.'))
 clock('stage3_pilot_complete',summaries=summaries)
if __name__=='__main__':freeze()if sys.argv[1]=='freeze'else run()
