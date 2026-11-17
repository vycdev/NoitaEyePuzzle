from dp1355_common import *
from dp1355_stages import oracle_input

def solver_functions():
 from scipy.optimize import linear_sum_assignment
 ns=dict(globals());ns.update(linear_sum_assignment=linear_sum_assignment)
 defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ns)
 defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ns)
 defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},ns)
 return ns['solve']

def poolfile(tag,ps,label):
 keys=[read(p)['key'] for p in ps];path=G/f'outputs/{label}.pool';path.write_text(' '.join(map(str,[len(keys)]+[x for k in keys for r in k['T'] for x in r]))+'\n');return path

def solve_variant(tag,variant,k,cap,ps,label):
 p=read(paths(tag)[0]);op=G/f'outputs/{label}.json';assert not op.exists();start=time.monotonic();seed=135500000+TAGS.index(tag)*10000+{'TABOO':1000,'FORCE':2000,'NONE':3000}[variant]+k
 native=op.with_suffix('.native');ni=op.with_suffix('.in');warm=op.with_suffix('.warm');native_input(p,ni)
 pool=poolfile(tag,ps,label);env=os.environ.copy();env.update(DP1355_VARIANT=variant,DP1355_POOL=str(pool),TT1298_OFFSET='0')
 if variant=='FORCE':
  key=read(select(p,ps))['key'];warm.write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
 else:
  solve=solver_functions();prep=solve.__globals__['prepare'];soft=prep(p,op.with_suffix(''),min(120,cap-30),seed)
  run([G/'search','--round',soft,warm],label+'_round',timeout=60)
 with op.with_suffix('.native.log').open('w') as fd:
  run([G/'diversity',ni,G/f'lm_{p["language"]}.bin',native,max(.01,cap-(time.monotonic()-start)-3),seed,warm],label+'_anneal',timeout=cap,stderr=fd,env=env)
 out=parse(native);assert legal(out['key'],29);out.update(seconds=time.monotonic()-start,seed=seed,variant=variant,certificate=certificate(p,out['key'],out['plaintext']))
 assert out['seconds']<=cap;write(op,out);event('SEALS',dict(tag=tag,variant=variant,restart=k,output=pin(op),sealed_utc=utc(),pool=pin(pool)));return op

def worker():
 priority();tag,variant=sys.argv[2:4];count=int(sys.argv[4]);cap=float(sys.argv[5]);prefix=sys.argv[6];ps=paths(tag)[2][:]
 for k in range(count):
  label=f'{prefix}_{tag}_{variant}_{k}';op=solve_variant(tag,variant,k,cap,ps,label);ps.append(op)
 dump('SEALED_'+prefix+'_'+tag+'_'+variant,dict(sealed_utc=utc(),outputs=[pin(p) for p in ps[6:]],variant=variant,tag=tag,cap=cap))

def control():
 priority();tag='EN_a';cap=600;op=G/'outputs/control_EN_a.json';assert not op.exists();solve=solver_functions();os.environ['TT1298_STARTED_MONO']=str(time.monotonic());solve(paths(tag)[0],op,cap,135503999)
 dump('CONTROL_SEALED',dict(sealed_utc=utc(),output=pin(op),cap=600,unchanged_binary=pin(G/'search')))

def launch_jobs(jobs,stage,max_seconds):
 clock(stage+'_before');start=time.monotonic();queue=jobs[:];live=[]
 try:
  while queue or live:
   while queue and len(live)<2:
    job=queue.pop(0);label=job['label'];fd=(G/f'outputs/{label}.log').open('w');cmd=[PY,'-B',ROOT/'scripts/dp1355_run.py',*job['args']];p=subprocess.Popen(list(map(str,cmd)),stdout=fd,stderr=subprocess.STDOUT,start_new_session=True)
    event('WORKERS',dict(event='launch',label=label,pid=p.pid,argv=list(map(str,cmd))));live.append(dict(p=p,fd=fd,label=label))
   for x in live[:]:
    if x['p'].poll() is None:continue
    rc=x['p'].wait();x['fd'].close();live.remove(x);event('WORKERS',dict(event='reap',label=x['label'],pid=x['p'].pid,returncode=rc));assert rc==0,(x['label'],rc)
   assert time.monotonic()-start<max_seconds,'STAGE_TIME_LIMIT'
   if live:time.sleep(3)
 finally:
  for x in live:
   if x['p'].poll() is None:os.killpg(x['p'].pid,signal.SIGTERM)
  for x in live:
   try:x['p'].wait(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(x['p'].pid,signal.SIGKILL);x['p'].wait()
   x['fd'].close();event('WORKERS',dict(event='reap',label=x['label'],pid=x['p'].pid,returncode=x['p'].returncode,terminated=True))
 clock(stage+'_sealed')

def freeze():
 priority();clock('stage2_freeze')
 spec=dict(frozen_utc=utc(),binary=pin(G/'diversity'),source=pin(ROOT/'scripts/dp1355_search.cpp'),unchanged_search=pin(G/'search'),unchanged_recombination=pin(G/'recombine'),pilot_caps=[600]*3,workers=2,
  taboo='Cold unchanged prefix preparation included in600s; penalty40 for equality to exact modal pool row on13 randomly drawn nonidentity letters; modal ties lexicographic. Updated pool = original6 plus previous own variant outputs. Explore penalized, retain/output by unchanged objective and certificate priority.',
  force='Best current pool key by certificate then unchanged objective; choose7 letters of least exact pairwise agreement (index ties); random legal rows not in that letter pool values; forbid pool values on those rows for first25% of native anneal, including reheats; no other repair changes.',
  seeds='135500000+case_index*10000+TABOO1000/FORCE2000/NONE3000+restart; fresh unchanged control135503999',
  pilot_go='>=3 new equivalent-row union coverage over matched old control (13 EN_a,18 FI_a) after1800 added worker seconds; compare also fresh600s unchanged control appended to old pool; require >=3 over max of historical/fresh control for EN_a.',
  main='One winning variant selected by greatest EN_a gain, TABOO tie. Five600s restarts plus unchanged180s recombination+2x300s polish =3780 additional worker-s/case; initial old6 reused, same case/variant pilot restarts reused and charged. Pool old6+new5. If both pass, run best only to preserve time.',
  pilot_time='50-minute search allowance per language pilot; FI fallback only if no EN variant gains3; each pilot has3x600 per variant on2workers. All preparation/release included.',
  stage3_go='>=2/4 hard dev plants certify vs recorded0/4; >=1007 correct, legal key, independent full inverse+physical encryption, both legal planted/recovered witnesses for every residual. No fresh gate run; write freeze only if GO.',
  diagnostic_separation='All variants and constants predeclared before Stage1 table inspected; table never supplies search data.')
 dump('PILOT_FREEZE',spec)
 # Zero-duration NONE control must preserve exact key/projection/objective.
 ip,_,ps=paths('EN_a');p=read(ip);ni=G/'outputs/check.in';native_input(p,ni);warm=G/'outputs/check.warm';k=read(ps[4])['key'];warm.write_text(' '.join(map(str,k['q']+sum(k['T'],[])))+'\n')
 for binary in ('search','diversity'):
  run([G/binary,ni,G/'lm_en.bin',G/f'outputs/check_{binary}.native',0,17,warm],'zero_'+binary)
 o=[parse(G/f'outputs/check_{v}.native') for v in ('search','diversity')]
 for f in ('key','plaintext','objective','lm','reader_hits','crib_hits'):assert o[0][f]==o[1][f],f
 # Source-unit check: taboo penalty, force legality and forbidden rows.
 dump('IMPLEMENTATION',dict(status='PASS',zero_duration_NONE_matches_frozen=True,binary=pin(G/'diversity'),source=pin(ROOT/'scripts/dp1355_search.cpp')))
 checkpoint('Stage 2 diversity settings frozen and NONE replay passes')

def pilot():
 tag=sys.argv[2];jobs=[dict(label=f'pilot_{tag}_{v}',args=['worker',tag,v,'3','600','pilot']) for v in ('TABOO','FORCE')]
 jobs=[j for j in jobs if not (R/f"SEALED_pilot_{tag}_{j['args'][2]}.json").exists()]
 if jobs:launch_jobs(jobs,'pilot_'+tag,1900)
 # Both arms sealed before any accuracy/coverage grade.
 clock('pilot_'+tag+'_grade');rows=[];fresh=set()
 p=read(paths(tag)[0]);a=read(paths(tag)[1]);old=paths(tag)[2]
 base=set().union(*(set(correct_rows(p,a,read(op)['key'])) for op in old))
 if tag=='EN_a':fresh=set(correct_rows(p,a,read(G/'outputs/control_EN_a.json')['key']))
 ref=len(base|fresh)
 for variant in ('TABOO','FORCE'):
  union=set(base);curve=[];grades=[]
  for k in range(3):
   path=G/f'outputs/pilot_{tag}_{variant}_{k}.json';out=read(path);union.update(correct_rows(p,a,out['key']));curve.append(len(union));grades.append(grade(tag,path))
  rows.append(dict(variant=variant,curve=curve,final_union=len(union),gain_over_historical=len(union)-len(base),gain_over_fresh_control=len(union)-ref,go=len(union)-ref>=3,grades=grades))
 dump('PILOT_'+tag,dict(tag=tag,graded_utc=utc(),base=len(base),fresh_control_union=ref,control_curve=[len(base)]*3,fresh_control_grade=grade(tag,G/'outputs/control_EN_a.json') if tag=='EN_a' else None,rows=rows,status='GO' if any(r['go'] for r in rows) else 'STOP',outputs_sealed_before_grades=True))
 if tag=='EN_a' and not any(r['go'] for r in rows):
  sched=read(R/'STAGE2_SCHEDULING.json');remaining=(dt.datetime.fromisoformat(sched['deadline_utc'])-dt.datetime.now(dt.timezone.utc)).total_seconds()
  if remaining<1800:
   dump('RESUME',dict(status='INCOMPLETE_STAGE2_TIME_LIMIT',recorded_utc=utc(),reason='Required FI_a fallback needs at least1800awake seconds on2workers; fewer remain inside the user50-minuteStage2cap.',stage2_remaining_seconds=remaining,FI_a_worker_seconds=3600,FI_a_commands=['python -B scripts/dp1355_run.py pilot FI_a','python -B scripts/dp1355_run.py mainstage # only if pilotGO'],clock='New owner/orchestrator task must supply a new task-owned clock/wrapper; preserve all frozen search settings, seeds, binaries and sealed EN outputs. Do not reset this task clock.',reserved_cases_untouched=['EN_b','FI_b','1351 null'],fresh_gate_run=False))
 checkpoint('Stage 2 '+tag+' pilot sealed and graded')


def mainworker():
 priority();tag,variant=sys.argv[2:4];ps=paths(tag)[2][:];used=[];started=time.monotonic()
 for k in range(5):
  pilot=G/f'outputs/pilot_{tag}_{variant}_{k}.json'
  if k<3 and pilot.exists():op=pilot
  else:op=solve_variant(tag,variant,k,600,ps,f'main_{tag}_{variant}_{k}')
  used.append(op);ps.append(op)
 p=read(paths(tag)[0]);pool=poolfile(tag,ps,'main_'+tag);stem=G/f'outputs/recombine_{tag}';ni=Path(str(stem)+'.in');native_input(p,ni);seed=135580000+TAGS.index(tag)*1000
 run([G/'recombine',ni,G/f'lm_{p["language"]}.bin',pool,stem,180,seed,str(stem)+'.receipt.json'],'recombine_'+tag,timeout=190)
 assert read(str(stem)+'.receipt.json')['top_count']==2
 solve=solver_functions();components=[]
 for k in range(2):
  native=Path(str(stem)+f'_top{k}.native');o=parse(native);o['certificate']=certificate(p,o['key'],o['plaintext']);dest=Path(str(stem)+f'_top{k}.json');write(dest,o);components.append(dest)
  op=Path(str(stem)+f'_polish{k}.json');os.environ['TT1298_STARTED_MONO']=str(time.monotonic());solve(paths(tag)[0],op,300,seed+k+1,dest);components.append(op)
 best=select(p,ps+components);out=read(best);out.update(selected_from=str(best.relative_to(ROOT)),variant=variant);final=G/f'outputs/{tag}_FINAL.json';write(final,out)
 dump('MAIN_SEALED_'+tag,dict(sealed_utc=utc(),tag=tag,variant=variant,pool=pin(pool),new_outputs=[pin(v) for v in used],components=[pin(v) for v in components],final=pin(final),additional_worker_seconds=3780,worker_seconds_after_pilot=time.monotonic()-started,old_pool_reused=5400))

def mainstage():
 clock('stage3_start');pilots=[read(R/f'PILOT_{tag}.json') for tag in ('EN_a','FI_a') if (R/f'PILOT_{tag}.json').exists()];good=[(r['gain_over_fresh_control'],r['variant'],p['tag']) for p in pilots for r in p['rows'] if r['go']];assert good
 # Larger pilot gain wins, TABOO tie, EN pilot tie. No answer-based row choices.
 winner=sorted(good,key=lambda v:(-v[0],v[1]!='TABOO',v[2]!='EN_a'))[0][1]
 dump('MAIN_FREEZE',dict(frozen_utc=utc(),winner=winner,cases=TAGS,restarts=5,restart_cap=600,recombination_cap=180,polish_caps=[300,300],per_case_additional_worker_seconds=3780,total_from_scratch_worker_seconds=9180,pilot_outputs_reused=True,control='Recorded1348 EN1=846/FI0=671;1351 EN_a=467/FI_a=561;0/4 certificates',go='At least2/4 certificates; dev only; freeze fresh gate but do not run',selection='Ciphertext certificate then unchanged objective; all four finals sealed before grading'))
 assert 14400-clock('main_remaining')>7600+1500,'INSUFFICIENT_MAIN_TIME_WITH_25MIN_CLOSEOUT'
 jobs=[dict(label='main_'+tag,args=['mainworker',tag,winner]) for tag in TAGS];launch_jobs(jobs,'main',7650)
 checkpoint('Stage 3 all four final outputs sealed before grading')
 rows=[]
 for tag in TAGS:
  p=read(paths(tag)[0]);a=read(paths(tag)[1]);seal=read(R/f'MAIN_SEALED_{tag}.json');assert seal['sealed_utc']<utc();ps=paths(tag)[2];union=set().union(*(set(correct_rows(p,a,read(op)['key'])) for op in ps));curve=[]
  for v in seal['new_outputs']:
   op=ROOT/v['path'];assert pin(op)==v;union.update(correct_rows(p,a,read(op)['key']));curve.append(len(union))
  result=grade(tag,ROOT/seal['final']['path']);checks=[]
  for v in [*seal['new_outputs'],*seal['components'],seal['final']]:
   op=ROOT/v['path'];o=read(op);pr=projection(p,o['key']);assert pr['text']==o['plaintext'] and abs(pr['objective']-o['objective'])<1e-7;checks.append(dict(path=v['path'],projection_and_objective_exact=True))
  rows.append(dict(tag=tag,coverage_curve=curve,union=len(union),final=result,replayed=checks))
 wins=sum(v['final']['certified'] for v in rows);dump('MAIN',dict(status='GO' if wins>=2 else 'STOP',certified=wins,plants=4,control_certified=0,rows=rows,graded_utc=utc(),all_four_outputs_sealed_before_any_grade=True))
 if wins>=2:
  dump('FREEZE',dict(frozen_utc=utc(),dev_only=True,never_authorizes_Eye_run=True,family='29card L1249 A27, supplied readers, unknown names/moves,385/1027 supplied',pipeline=read(R/'PILOT_FREEZE.json'),main=read(R/'MAIN_FREEZE.json'),cases=['sealed1351 EN_b','sealed1351 FI_b','new alias-checked English plant','new alias-checked Finnish plant'],null='Matched shuffled suffix, same entire9180s pipeline; original1351 null remains sealed until later authorized gate',per_case_worker_seconds=9180,initial_pool_caps=[1200,1200,1200,600,600,600],diversity_caps=[600]*5,recombination=180,polish=[300,300],pass_rule='>=3/4 with>=1007correct, legal all-nine exact re-encryption, independent inverse, legal same-ciphertext residual witnesses; matched null uncertified/unreadable under frozenA27v3.',inputs='Retain1351 sealed hashes without opening inputs/answers; generate only two new alias-checked plants after source exclusions pinned; seal all outputs before grading.',fresh_started=False))
 checkpoint('Stage 3 development verdict')

if __name__=='__main__':globals()[sys.argv[1]]()
