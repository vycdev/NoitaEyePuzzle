"""COPYSPAN puzzle bookkeeping; task-owned paths and bounded children."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/copyspan_1221_20261109';G=ROOT/'generated/cs1221'
for x in ('tmp','cache','books','inputs','answers','outputs','logs'):(G/x).mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-09T06:11:38+00:00');DEADLINE=START+dt.timedelta(hours=4);CUTOFF=DEADLINE-dt.timedelta(minutes=20)
PY='/Users/vycdev/eyeloop/venv/bin/python';L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60]
LAST_DISK=0

def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(q,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(n,x):
 # Bound each compact receipt; additional chunks preserve every event.
 p=R/(n+'.jsonl');i=0
 while p.exists() and p.stat().st_size>=512*1024:
  i+=1;p=R/(n+f'_{i:03}'+'.jsonl')
 with p.open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')

def disk(stage,launch=False):
 global LAST_DISK
 free=shutil.disk_usage(ROOT).free;LAST_DISK=time.monotonic();event('DISK1221',dict(stage=stage,free_bytes=free))
 if launch:assert free>=6*1024**3,'DISK_BELOW_6_GiB'
 return free
def heartbeat(stage):
 if time.monotonic()-LAST_DISK>=30:assert disk(stage)>=3*1024**3,'DISK_BELOW_3_GiB'
 assert dt.datetime.now(dt.timezone.utc)<DEADLINE,'FOUR_HOUR_CAP'
def clock(stage):
 heartbeat(stage);elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();event('CLOCK1221',dict(stage=stage,awake_seconds=elapsed,method='Conservative UTC elapsed, nonsleeping Mac'));return elapsed

def gitread(path,rev='ad2faa837'):
 return subprocess.check_output(['git','show',rev+':'+path],text=True)
def defs(path,names,ns,source=None):
 s=Path(path).read_text() if source is None else source;nodes=[n for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def run(cmd,label,cap=120):
 clock(label);disk('before:'+label,True);log=G/'logs'/f'{label}.log';tick=time.monotonic();reason='EXIT'
 with log.open('w') as f:
  p=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy());event('CHILDREN1221',dict(label=label,pid=p.pid,action='launch',cmd=cmd))
  try:
   while p.poll() is None:
    time.sleep(.5)
    if disk_due():
     if disk('running:'+label)<3*1024**3:reason='DISK';p.terminate();break
    if time.monotonic()-tick>cap or dt.datetime.now(dt.timezone.utc)>=CUTOFF:reason='TIME';p.terminate();break
   try:code=p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();code=p.wait()
  finally:
   if p.poll() is None:p.kill();p.wait()
 event('CHILDREN1221',dict(label=label,pid=p.pid,action='reaped',code=code,seconds=time.monotonic()-tick,reason=reason));return dict(code=code,seconds=time.monotonic()-tick,log=pin(log),reason=reason)
def disk_due():return time.monotonic()-LAST_DISK>=30
def pushed(name):assert subprocess.check_output(['git','show','origin/main:'+str((R/(name+'.json')).relative_to(ROOT))])==(R/(name+'.json')).read_bytes()
def checkpoint(label,ledger=False):
 clock('checkpoint:'+label);disk('before_git',True);paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('cs1221_*')]+[str(R.relative_to(ROOT)),'.gitignore','notes/COPYSPAN_20261109.md']
 if ledger:paths+=['notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending']
 subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','COPYSPAN step1221: '+label],check=True)
 for _ in range(12):
  assert shutil.disk_usage(ROOT).free>=6*1024**3
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
if __name__=='__main__':checkpoint(sys.argv[1],True)
