"""Owned Marathon107 puzzle research utilities; no target access on import."""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/cs1213';R=ROOT/'results/chartsplit_1213_20261109'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time,shutil
from functools import lru_cache
for p in (G,R,*[G/n for n in ('tmp','cache','books','inputs','answers','outputs','logs')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
START=dt.datetime.fromisoformat('2026-11-09T01:15:37+00:00');DEADLINE=START+dt.timedelta(hours=4)
PY='/Users/vycdev/eyeloop/venv/bin/python';ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113];ALIGN=[54,57,60,50,52,54,56,58,60]
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp')
 with tmp.open('w')as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(n,x):
 with(R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();event('CLOCK1213',dict(stage=stage,awake_seconds=elapsed,method='UTC elapsed on owner-declared never-sleeping Mac'));assert elapsed<14400;return elapsed
def disk(stage,launch=True):
 free=shutil.disk_usage(ROOT).free;event('DISK1213',dict(stage=stage,free_bytes=free));assert free>=(5 if launch else 3)*1024**3,'DISK_GUARD';return free
def worker_policy(stage):
 p=subprocess.run(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],capture_output=True,text=True,check=True);s=p.stdout.strip();n=1 if ' running' in s else 2;event('WORKERS1213',dict(stage=stage,status=s,worker_limit=n,threads=1));return n
def wave(jobs,label):
 clock(label);limit=worker_policy(label);pending=list(jobs);active={};done={};stopAt={};beat=time.monotonic()
 try:
  while pending or active:
   while pending and len(active)<limit:
    tag,command,cap=pending.pop(0)
    if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<=300:
     m=dict(tag=tag,seconds=0,cap=cap,returncode=None,reason='TASK_TIME_LIMIT',launched=False,reaped=None,command=command);event('CHILDREN1213',m);done[tag]=m;continue
    disk('before_'+tag)
    log=(G/f'logs/{tag}.log').open('w');p=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy());active[p.pid]=(tag,p,cap,time.monotonic(),log,command);stopAt[p.pid]=min(cap,max(0,(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()-300))
   for pid,(tag,p,cap,start,log,cmd)in list(active.items()):
    rc=p.poll();elapsed=time.monotonic()-start;reason='EXIT'
    if rc is None and elapsed>stopAt[pid]:p.kill();rc=p.wait();reason='TASK_TIME_LIMIT'if stopAt[pid]<cap else'TIME'
    if rc is not None:
     p.wait();log.close();m=dict(tag=tag,pid=p.pid,launched=True,seconds=elapsed,cap=cap,effective_global_cap=stopAt[pid],returncode=rc,reason=reason if rc==0 or reason in('TIME','TASK_TIME_LIMIT')else'CHILD_ERROR',reaped=True,command=cmd);event('CHILDREN1213',m);done[tag]=m;del active[pid];del stopAt[pid]
   if time.monotonic()-beat>=30:
    disk('heartbeat_'+label,False);write(R/'PROGRESS1213.json',dict(utc=utc(),wave=label,active=[dict(tag=x[0],seconds=time.monotonic()-x[3])for x in active.values()],pending=len(pending)));print(label,[(x[0],round(time.monotonic()-x[3]))for x in active.values()],flush=True);beat=time.monotonic()
   if pending or active:time.sleep(1)
 except BaseException:
  for tag,p,cap,start,log,cmd in active.values():
   if p.poll()is None:p.kill()
   p.wait();log.close()
  raise
 return done
def checkpoint(label):
 paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('cs1213_*')]+[str(R.relative_to(ROOT)),'notes/CHARTSPLIT_20261109.md','notes/pending/step1213_IDEAS_ROWS.md'];paths=[p for p in paths if(ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','CHARTSPLIT step1213: '+label],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','--autostash','origin','main'],check=True,timeout=60)
 raise RuntimeError('push retries exhausted')
if __name__=='__main__':checkpoint(sys.argv[1])
