"""Resumable frozen PORTFOLIO continuation for synthetic Noita puzzle plants.

No answer path is resolved or opened. Original solver and input-only assess
functions are extracted unchanged. This wrapper supplies the newly authorized
12-hour clock, durable restart reservations, output seals, and child cleanup.
Every started seed is spent at most once, even after an interruption.
"""
import os, sys
sys.dont_write_bytecode=True
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
 os.environ[_k]='1'
import argparse, ast, collections, datetime as dt, fcntl, hashlib, itertools, json, math, random, shutil, signal, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
B=ROOT/'results/portfolio_cont_1372/generated'
H=ROOT/'results/portfolio_1360_20261117/LONGJOB_HANDOFF.json'
PY='/Users/vycdev/eyeloop/venv/bin/python'
MIN_FREE=6*1024**3

def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);temp=p.with_name(p.name+'.tmp.'+str(os.getpid()))
 with temp.open('w') as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.replace(temp,p)
def pin(p):
 p=Path(p);raw=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def check(p,rec):
 got=pin(p);assert (got['bytes'],got['sha256'])==(rec['bytes'],rec['sha256']),('PIN_MISMATCH',str(p))
 return got
def defs(p,names,ns):
 nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def disk():return shutil.disk_usage(ROOT).free

def guard(workers,free=None):
 assert 1<=workers<=2,'WORKERS_MUST_BE_1_OR_2'
 assert (disk() if free is None else free)>=MIN_FREE,'DISK_BELOW_6_GIB'

def external_clock(stage,launch=False,solver=False,**kw):
 # Solver calls only at round/search boundaries. Root owns the persistent clock.
 guard(int(os.environ.get('LONGJOB_WORKERS','2')))
 deadline=float(os.environ.get('PC1372_DEADLINE_EPOCH','0'))
 assert deadline>time.time(),'AUTHORIZED_LONGJOB_CLOCK_EXPIRED'
 return 43200-(deadline-time.time())

def runtime_links():
 runtime=B/'runtime';(runtime/'tmp').mkdir(parents=True,exist_ok=True)
 for name in ('search','lm_en.bin','lm_en.npz','lm_fi.bin','lm_fi.npz'):
  dest=runtime/name;target=ROOT/'generated/pf1360'/name
  if dest.is_symlink():assert dest.resolve()==target.resolve()
  elif not dest.exists():
   try:dest.symlink_to(target)
   except FileExistsError:
    # Another own worker may have created this exact pinned link meanwhile.
    assert dest.is_symlink() and dest.resolve()==target.resolve()
  else:assert dest.read_bytes()==target.read_bytes()
 return runtime

def namespace(solver=False):
 import numpy as np
 runtime=runtime_links()
 ns=dict(os=os,sys=sys,ast=ast,collections=collections,dt=dt,hashlib=hashlib,itertools=itertools,json=json,math=math,random=random,shutil=shutil,subprocess=subprocess,time=time,Path=Path,np=np,ROOT=ROOT,G=runtime,R=B,PY=PY,ABC='abcdefghijklmnopqrstuvwxyz ',_TABLES={},clock=external_clock,signal=signal)
 defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','readers','inverse','defect','legal','encrypt','decrypt','certificate'},ns)
 defs(ROOT/'scripts/pf1360_common.py',{'tables_for','assess'},ns)
 defs(ROOT/'scripts/tq1283_replay.py',{'physical'},ns)
 if solver:
  from scipy.optimize import linear_sum_assignment
  ns['linear_sum_assignment']=linear_sum_assignment
  defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ns)
  defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ns)
  defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},ns)
  defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},ns)
 return ns

def verify(h,smoke):
 wrapper_freeze=read(ROOT/'results/portfolio_cont_1372/FREEZE.json')
 assert wrapper_freeze['handoff']==pin(H)
 for rec in wrapper_freeze['runtime_sources']:check(ROOT/rec['path'],rec)
 pins=h['solver_pins']+[h[x] for x in ('freeze','rule_source','portfolio_source')]
 f=read(ROOT/h['freeze']['path']);pins += [f['driver_source'],f['dev_separation']]
 for rec in pins:check(ROOT/rec['path'],rec)
 assert h['seconds_per_restart']==1200 and h['threshold']==-2.46
 assert len(h['null_completed'])==3 and not any(x['accepted'] or x['readable'] or x['certified'] for x in h['null_completed'])
 assert {c['tag'] for c in h['cases']}=={'fresh0_en','fresh1_en'}
 for c in h['cases']:
  check(ROOT/c['input']['path'],c['input'])
  check(ROOT/'generated/pf1360/inputs'/Path(c['input']['path']).name,c['input'])
  assert len(c['next_seeds'])==c['remaining_restart_cap']==30-c['completed_restarts']
 if smoke:
  spec=read(ROOT/'generated/gr1372/SMOKE_SPEC.json')
  assert spec['development_only'] and spec['tag']=='dev_en'
  assert not any('fresh' in part for part in Path(spec['input']).parts)
  check(ROOT/spec['input'],spec['input_pin'])
  cases=[dict(tag=f'dev_en{i}',input=dict(path=spec['input']),next_restart=1,completed_restarts=0,next_seeds=[13720001+i],remaining_restart_cap=1) for i in range(2)]
  return cases,float(spec['cap']),[c['tag'] for c in cases]
 return h['cases'],1200.0,['fresh1_en','fresh0_en']

def worker(ip,op,cap,seed):
 for name in ('tmp','cache'):(B/name).mkdir(parents=True,exist_ok=True)
 os.environ.update(TMPDIR=str(B/'tmp'),TMP=str(B/'tmp'),TEMP=str(B/'tmp'),XDG_CACHE_HOME=str(B/'cache'))
 ns=namespace(solver=True);ns['solve'](ip,op,float(cap),int(seed))

def stop_group(proc):
 if proc.poll() is None:
  os.killpg(proc.pid,signal.SIGTERM)
  try:proc.wait(timeout=4)
  except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()

def guardian(reservation,lockfd):
 row=read(reservation);parent=os.getppid();proc=None;reason='worker_exit';started=time.monotonic()
 stopping=False
 def stop(*_):
  nonlocal stopping
  stopping=True
 signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
 env=os.environ.copy();env['TT1298_STARTED_MONO']=str(started)
 try:
  with (ROOT/row['log']).open('w') as fd:
   proc=subprocess.Popen([PY,'-B',str(Path(__file__).resolve()),'--worker',row['input'],row['output'],str(row['cap']),str(row['seed'])],cwd=ROOT,stdout=fd,stderr=subprocess.STDOUT,env=env,start_new_session=True)
   while proc.poll() is None:
    if stopping or os.getppid()!=parent:reason='coordinator_interrupted';break
    if time.monotonic()-started>=row['cap']:reason='inclusive_cap';break
    time.sleep(.5)
   stop_group(proc)
 finally:
  if proc is not None:stop_group(proc)
  write(ROOT/row['summary'],dict(utc=utc(),returncode=None if proc is None else proc.returncode,reason=reason,wall_seconds=time.monotonic()-started,worker_reaped=proc is not None and proc.poll() is not None))
  os.close(lockfd)

def run(resume,smoke):
 workers=int(os.environ.get('LONGJOB_WORKERS','2'));guard(workers)
 B.mkdir(parents=True,exist_ok=True)
 lock=(B/'LOCK').open('a+')
 try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BlockingIOError:raise RuntimeError('PRIOR_OWN_GUARDIAN_STILL_ACTIVE')
 h=read(H);cases,cap,initial_queue=verify(h,smoke);bytag={c['tag']:c for c in cases}
 runtime_links()  # Complete immutable shared links before any worker launches.
 sp=B/'CHECKPOINT.json'
 if sp.exists():
  assert resume,'USE_RESUME';s=read(sp)
  assert s['handoff']==pin(H) and s['smoke']==smoke
 else:
  # External owner authorization is this requested job; no historical clock reset.
  s=dict(name='portfolio_cont_1372',created_utc=utc(),started_epoch=time.time(),deadline_epoch=time.time()+43200,handoff=pin(H),smoke=smoke,queue=initial_queue,counts={c['tag']:c['completed_restarts'] for c in cases},reservations=[],completed=[],accepted={},null_calls=0,answers_opened=0,wave=0)
  write(sp,s)
 os.environ['PC1372_DEADLINE_EPOCH']=str(s['deadline_epoch'])
 active={};ns=None;last_progress=0;terminating=False
 def terminate(*_):
  nonlocal terminating
  terminating=True
 signal.signal(signal.SIGTERM,terminate);signal.signal(signal.SIGINT,terminate)
 def progress(status):
  nonlocal last_progress
  s['updated_utc']=utc();s['status']=status;write(sp,s)
  remaining={tag:max(0,c['completed_restarts']+len(c['next_seeds'])-s['counts'][tag]) for tag,c in bytag.items() if tag not in s['accepted']}
  best={tag:max((r.get('assessment',{}).get('suffix_mean',-1e100) for r in s['completed'] if r['tag']==tag),default=None) for tag in bytag}
  write(B/'PROGRESS.json',dict(**s,remaining_restarts=remaining,best_suffix_mean=best,active=list(active),workers=workers,free_bytes=disk()))
  last_progress=time.monotonic()
 def finish(row):
  nonlocal ns
  name=row['name'];summary=read(ROOT/row['summary']) if (ROOT/row['summary']).exists() else dict(returncode=None,reason='interrupted_before_guardian',wall_seconds=0)
  result=dict(name=name,tag=row['tag'],restart=row['restart'],seed=row['seed'],cap=row['cap'],summary=summary,input=bytag[row['tag']]['input'],status='spent_without_output')
  op=ROOT/row['output']
  if summary['returncode']==0 and op.exists():
   # Persist raw-byte output seal before parsing or making an input-only decision.
   seal=dict(utc=utc(),output=pin(op),tag=row['tag'],restart=row['restart'],seed=row['seed'],answer_opened=False)
   write(B/'seals'/(name+'.json'),seal)
   if ns is None:ns=namespace()
   p=read(ROOT/row['input']);out=read(op);assessment=ns['assess'](p,out,h['threshold'])
   assert out['seconds']<=row['cap']
   result.update(status='sealed',output=seal['output'],seal=pin(B/'seals'/(name+'.json')),seconds=out['seconds'],assessment=assessment)
   if assessment['accepted']:s['accepted'][row['tag']]=result
  s['completed'].append(result)
  progress('running')
  print(json.dumps(dict(event='restart_finished',name=name,status=result['status'],accepted=result.get('assessment',{}).get('accepted',False))),flush=True)
 # Reconcile durable reservations after a crash. No started seed is ever replayed.
 done={x['name'] for x in s['completed']}
 for row in s['reservations']:
  if row['name'] not in done:finish(row)
 try:
  while True:
   s['queue']=[t for t in s['queue'] if t not in s['accepted'] and s['counts'][t]<bytag[t]['completed_restarts']+len(bytag[t]['next_seeds'])]
   if not active:
    if terminating:break
    if not s['queue']:progress('complete');write(B/'RESULT.json',dict(**s,finished_utc=utc(),grading_performed=False));return
    if time.time()+cap+15>s['deadline_epoch']:progress('authorized_clock_limit');write(B/'RESULT.json',dict(**s,grading_performed=False));return
    guard(workers);s['wave']+=1
    # Same frozen round-robin, one endpoint per plant within a wave.
    jobs=[]
    for _ in range(min(workers,len(s['queue']))):
     tag=s['queue'].pop(0);s['queue'].append(tag);jobs.append(tag)
    for tag in jobs:
     guard(workers);c=bytag[tag];restart=s['counts'][tag]+1;idx=restart-c['next_restart'];seed=c['next_seeds'][idx]
     name=f'{tag}_r{restart:02d}';folder=B/'restarts'/name;folder.mkdir(parents=True,exist_ok=True)
     row=dict(name=name,tag=tag,restart=restart,seed=seed,cap=cap,input=str((ROOT/c['input']['path']).resolve()),output=str((folder/'output.json').relative_to(ROOT)),summary=str((folder/'CHILD.json').relative_to(ROOT)),log=str((folder/'worker.log').relative_to(ROOT)),reserved_utc=utc())
     assert not (folder/'RESERVATION.json').exists(),'SEED_ALREADY_RESERVED'
     write(folder/'RESERVATION.json',row);s['counts'][tag]=restart;s['reservations'].append(row);progress('running')
     proc=subprocess.Popen([PY,'-B',str(Path(__file__).resolve()),'--guardian',str(folder/'RESERVATION.json'),str(lock.fileno())],cwd=ROOT,pass_fds=(lock.fileno(),))
     active[name]=(proc,row)
   for name,(proc,row) in list(active.items()):
    if proc.poll() is not None:
     proc.wait();del active[name];finish(row)
   if terminating:break
   if time.monotonic()-last_progress>=30:progress('running')
   if active:time.sleep(1)
 finally:
  for proc,row in active.values():
   proc.terminate()
  for proc,row in active.values():
   try:proc.wait(timeout=8)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
  progress('interrupted') if terminating or active else None
  lock.close()

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');parser.add_argument('--smoke',action='store_true');parser.add_argument('--guard-check',nargs=2);parser.add_argument('--guardian',nargs=2);parser.add_argument('--worker',nargs=4)
 args=parser.parse_args()
 if args.guard_check:guard(int(args.guard_check[0]),int(args.guard_check[1]));print('GUARD_PASS')
 elif args.guardian:guardian(args.guardian[0],int(args.guardian[1]))
 elif args.worker:worker(*args.worker)
 else:run(args.resume,args.smoke)
