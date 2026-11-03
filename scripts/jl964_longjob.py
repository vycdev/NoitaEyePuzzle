#!/usr/bin/env python3
"""Offline cube-and-conquer with durable completion journal and bounded calls.
The coordinator performs no numerical search. Each child is single-threaded.
"""
import os,sys,json,time,hashlib,datetime,subprocess,signal,fcntl
from pathlib import Path
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'results/joint_long_964_20261103';G=D/'generated';PY='/Users/vycdev/eyeloop/venv/bin/python'
from jl964_cube import roots,split
from jl964_collect import certify
STOP=False

def rd(p):return json.loads(Path(p).read_text())
def wr(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n');q.replace(p)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def stop(*a):
 global STOP
 STOP=True

def start_state(arms,cap):return dict(version=1,started_utc=now(),cap_seconds=cap,turn=0,arms={a['id']:dict(status='OPEN',queue=roots(),active=[],done=[],split_max=0,seconds=0,arm=a)for a in arms},interrupted_seconds=0)

def incorporate(state,rec):
 s=state['arms'][rec['arm']];cid=rec['id']
 if cid in s['done']:return
 s['done'].append(cid);s['seconds']+=rec['seconds'];cube=rec['cube'];status=rec['grade']['status']
 if status in ['SOLVED','FAILED_CONTROL']:s['status']=status;s['queue']=[]
 elif status in ['UNKNOWN','SOLVED_ALTERNATE']:
  children=split(cube,s['arm']['partition'])
  if children:s['queue']+=children;s['split_max']=max(s['split_max'],children[0]['depth'])
  else:s['terminal_unknown']=s.get('terminal_unknown',0)+1
 if not s['queue']and not s['active']and s['status']=='OPEN':s['status']='OPEN'if s.get('terminal_unknown')else'REFUTED'

def progress(base,state,running):
 arms={name:dict(status=s['status'],cubes_done=len(s['done']),cubes_open=len(s['queue']),running=sum(v['arm']==name for v in running.values()),split_depth=s['split_max'],machine_seconds=s['seconds'],terminal_unknown=s.get('terminal_unknown',0))for name,s in state['arms'].items()}
 wr(base/'STATE.json',state);wr(base/'PROGRESS.json',dict(utc=now(),started_utc=state['started_utc'],arms=arms,cubes_done=sum(x['cubes_done']for x in arms.values()),cubes_open=sum(x['cubes_open']for x in arms.values()),split_depth=max(x['split_depth']for x in arms.values()),machine_seconds=sum(x['machine_seconds']for x in arms.values())+state['interrupted_seconds'],workers=len(running)))

def main():
 ap=__import__('argparse').ArgumentParser();ap.add_argument('--resume',action='store_true');ap.add_argument('--base',default=str(G));ap.add_argument('--arms-file');ap.add_argument('--cube-cap',type=float,default=1200);ap.add_argument('--job-seconds',type=float,default=44*3600);ap.add_argument('--stop-after',type=float,default=0);ap.add_argument('--max-completions',type=int,default=0);a=ap.parse_args()
 base=Path(a.base).resolve();assert base.is_relative_to(G.resolve());base.mkdir(parents=True,exist_ok=True);lock=(base/'LOCK').open('w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 workers=int(os.environ.get('LONGJOB_WORKERS','1'));assert workers in [1,2]
 from jl964_worker import offline
 offline()
 if not a.arms_file:
  freeze=rd(D/'CODE_FREEZE.json')
  for f,h in freeze['files'].items():assert sha(ROOT/f)==h,('CODE_PIN',f)
  assert sha(D/'JOINT_LONG_PROTOCOL.json')==freeze['protocol_sha256']
  assert sha(D/'INPUTS.json')==freeze['inputs_sha256']
  for f,h in freeze['answers'].items():assert sha(ROOT/f)==h,('ANSWER_COMMITMENT',f)
 arms=rd(a.arms_file)['arms']if a.arms_file else rd(D/'INPUTS.json')['arms']
 for ar in arms:assert sha(ROOT/ar['input'])==ar['input_sha256'],'arm input changed'
 state=rd(base/'STATE.json')if(base/'STATE.json').exists()else start_state(arms,a.job_seconds)
 assert list(state['arms'])==sorted([ar['id']for ar in arms])or set(state['arms'])==set(ar['id']for ar in arms)
 # Completed records are authoritative even across a crash before STATE write.
 for recpath in sorted((base/'completed').glob('*.json')):
  rec=rd(recpath);assert sha(ROOT/rec['output'])==rec['output_sha256'];incorporate(state,rec)
 hold=max([old.get('deadline_epoch',0)for v in state['arms'].values()for old in v['active']]+[0])
 while time.time()<hold+5:
  wr(base/'PROGRESS.json',dict(utc=now(),label='WAIT_PREVIOUS_OWN_CALL_CAP',remaining_seconds=hold+5-time.time(),workers=0))
  time.sleep(min(30,hold+5-time.time()))
 for s in state['arms'].values():
  for old in s['active']:
   if old['id']not in s['done']:s['queue'].insert(0,old['cube'])
  s['active']=[]
  if not s['queue']and s['status']=='OPEN':s['status']='OPEN'if s.get('terminal_unknown')else'REFUTED'
 running={};signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop);session=time.monotonic();last=0;session_done=0
 try:
  while True:
   elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(state['started_utc'])).total_seconds()
   if STOP or elapsed>=state['cap_seconds']or(a.stop_after and time.monotonic()-session>=a.stop_after)or(a.max_completions and session_done>=a.max_completions):break
   # Round robin follows the frozen priority list, not alphabetic STATE order.
   while len(running)<workers:
    chosen=None
    for j in range(len(arms)):
     idx=(state['turn']+j)%len(arms);s=state['arms'][arms[idx]['id']]
     if s['status']=='OPEN'and s['queue']:chosen=idx;break
    if chosen is None:break
    ar=arms[chosen];state['turn']=(chosen+1)%len(arms);s=state['arms'][ar['id']];cube=s['queue'].pop(0)
    cid=digest(dict(arm=ar['id'],packet=ar['input_sha256'],cube=cube));recpath=base/'completed'/f'{cid}.json'
    if recpath.exists():
     incorporate(state,rd(recpath));continue
    p=rd(ROOT/ar['input']);p['cube']=cube;ip=base/'calls'/f'{cid}.input.json';op=base/'calls'/f'{cid}.output.json';wr(ip,p)
    cap=min(a.cube_cap,state['cap_seconds']-elapsed);assert cap>0
    err=(base/'calls'/f'{cid}.stderr').open('w');proc=subprocess.Popen([PY,'-B','scripts/jl964_worker.py',str(ip),str(op),'--cap',str(cap)],stdout=err,stderr=err,cwd=ROOT)
    running[proc.pid]=dict(proc=proc,err=err,start=time.monotonic(),cap=cap,cube=cube,arm=ar['id'],id=cid,input=ip,output=op)
    s['active'].append(dict(id=cid,cube=cube,pid=proc.pid,deadline_epoch=time.time()+cap));progress(base,state,running)
   if not running:
    if all(s['status']!='OPEN'for s in state['arms'].values()):break
    progress(base,state,running);time.sleep(min(30,max(.1,state['cap_seconds']-elapsed)));continue
   for pid,item in list(running.items()):
    if pid not in running:continue
    proc=item['proc'];expired=time.monotonic()-item['start']>=item['cap']
    if proc.poll()is None and not expired:continue
    if proc.poll()is None:
     proc.terminate()
     try:proc.wait(timeout=5)
     except subprocess.TimeoutExpired:proc.kill();proc.wait()
     z=dict(status='UNKNOWN',key=None,plaintext=[],external_cap=True,cube=item['cube']);wr(item['output'],z)
    elif proc.returncode!=0:
     wr(item['output'],dict(status='FAILED_CONTROL',key=None,plaintext=[],worker_returncode=proc.returncode,error=(base/'calls'/f'{item["id"]}.stderr').read_text()[-4000:],cube=item['cube']))
    z=rd(item['output']);ar=next(v for v in arms if v['id']==item['arm']);p=rd(item['input']);elapsedcall=time.monotonic()-item['start']
    # Seal before evaluator answers are read.
    seal=dict(id=item['id'],arm=item['arm'],cube=item['cube'],input=str(item['input'].relative_to(ROOT)),input_sha256=sha(item['input']),output=str(item['output'].relative_to(ROOT)),output_sha256=sha(item['output']),seconds=elapsedcall,sealed_utc=now())
    wr(base/'seals'/f'{item["id"]}.json',seal)
    grade=certify(p,z,rd(ROOT/ar['answer']),ar['null']);rec=dict(**seal,grade=grade)
    if ar.get('pilot'):rec.update(pilot_answer=ar['answer'],null=ar['null'])
    wr(base/'completed'/f'{item["id"]}.json',rec);s=state['arms'][item['arm']];s['active']=[v for v in s['active']if v['id']!=item['id']]
    del running[pid];item['err'].close();incorporate(state,rec);session_done+=1
    if s['status']in ['SOLVED','FAILED_CONTROL']:
     for otherpid,other in list(running.items()):
      if other['arm']!=item['arm']:continue
      other['proc'].terminate()
      try:other['proc'].wait(timeout=5)
      except subprocess.TimeoutExpired:other['proc'].kill();other['proc'].wait()
      other['err'].close();state['interrupted_seconds']+=time.monotonic()-other['start'];s['active']=[v for v in s['active']if v['id']!=other['id']];del running[otherpid]
    progress(base,state,running)
    print(json.dumps(dict(arm=item['arm'],status=grade['status'],depth=item['cube']['depth'],seconds=elapsedcall)),flush=True)
   if time.monotonic()-last>=30:progress(base,state,running);last=time.monotonic()
   time.sleep(.5)
 finally:
  for item in running.values():
   proc=item['proc']
   if proc.poll()is None:
    proc.terminate()
    try:proc.wait(timeout=5)
    except subprocess.TimeoutExpired:proc.kill();proc.wait()
   item['err'].close();state['interrupted_seconds']+=time.monotonic()-item['start']
   s=state['arms'][item['arm']];s['queue'].insert(0,item['cube']);s['active']=[x for x in s['active']if x['id']!=item['id']]
   # A completed record is never repeated. Interrupted calls may be retried.
  running.clear();progress(base,state,running)
 if all(s['status']!='OPEN'for s in state['arms'].values())or elapsed>=state['cap_seconds']:
  if elapsed>=state['cap_seconds']:
   for s in state['arms'].values():
    if s['status']=='OPEN':s['status']='CAP_UNKNOWN'
  progress(base,state,running)
  wr(base/'RESULT.json',dict(complete=True,label='CAP_REACHED'if elapsed>=state['cap_seconds']else'COMPLETE',utc=now(),arms={n:s['status']for n,s in state['arms'].items()},progress=rd(base/'PROGRESS.json'),protocol_sha256=sha(D/'JOINT_LONG_PROTOCOL.json')))
 else:
  wr(base/'RESULT.json',dict(complete=False,label='CHECKPOINTED_STOP',utc=now(),arms={n:s['status']for n,s in state['arms'].items()},progress=rd(base/'PROGRESS.json'),protocol_sha256=sha(D/'JOINT_LONG_PROTOCOL.json')))
if __name__=='__main__':main()
