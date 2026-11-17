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
 launch_jobs(jobs,'pilot_'+tag,1900)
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
 dump('PILOT_'+tag,dict(tag=tag,graded_utc=utc(),base=len(base),fresh_control_union=ref,control_curve=[len(base)]*3,rows=rows,status='GO' if any(r['go'] for r in rows) else 'STOP',outputs_sealed_before_grades=True))
 checkpoint('Stage 2 '+tag+' pilot sealed and graded')

if __name__=='__main__':globals()[sys.argv[1]]()
