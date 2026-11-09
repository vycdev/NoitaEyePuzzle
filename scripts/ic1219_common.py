"""Owned ISOCOPY puzzle utilities; no historical module side effects."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/isocopy_1219_20261109';G=ROOT/'generated/ic1219'
for x in ('tmp','cache','books','inputs','answers','outputs','logs'):(G/x).mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-09T05:39:05+00:00');DEADLINE=START+dt.timedelta(hours=4)
PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60]
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(q,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(n,x):
 with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();event('CLOCK1219',dict(stage=stage,awake_seconds=elapsed,method='Conservative UTC elapsed; owner says Mac never sleeps'));assert elapsed<14400;return elapsed
def disk(stage,launch=True):
 free=shutil.disk_usage(ROOT).free;event('DISK_SAMPLES1219',dict(stage=stage,free_bytes=free))
 if launch:assert free>=6*1024**3,'DISK_BELOW_6_GiB'
 return free
def run(cmd,label,cap=None):
 clock(label);disk('before:'+label);log=G/'logs'/f'{label}.log';tick=time.monotonic();last=tick;reason='EXIT'
 with log.open('w') as f:
  p=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy());event('CHILDREN1219',dict(label=label,pid=p.pid,action='launch',cmd=cmd))
  try:
   while p.poll() is None:
    time.sleep(.5);now=time.monotonic()
    if now-last>=30:
     free=disk('running:'+label,False);last=now
     if free<3*1024**3:reason='DISK_BELOW_3_GiB';p.terminate();break
    if (cap is not None and now-tick>cap) or dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=20):reason='CALL_OR_AWAKE_CAP';p.terminate();break
   try:code=p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();code=p.wait();reason+=':KILL_OWN_CHILD'
  finally:
   if p.poll() is None:p.kill();p.wait()
 event('CHILDREN1219',dict(label=label,pid=p.pid,action='reaped',code=code,seconds=time.monotonic()-tick,reason=reason));return dict(code=code,seconds=time.monotonic()-tick,log=pin(log),reason=reason)
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def checkpoint(label,ledger=False):
 clock('checkpoint:'+label);paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('ic1219_*')]+[str(R.relative_to(ROOT)),'.gitignore']
 if (ROOT/'notes/ISOCOPY_20261109.md').exists():paths+=['notes/ISOCOPY_20261109.md']
 if ledger:paths+=['notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending']
 subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 # A read-only status refresh may briefly hold the same clone's index lock.
 # Wait for normal release; never unlink a lock or intervene in another process.
 for attempt in range(60):
  while (ROOT/'.git/index.lock').exists():
   if attempt>=59:raise RuntimeError('INDEX_LOCK_NOT_RELEASED')
   time.sleep(1);attempt+=1
  rr=subprocess.run(['git','-c','pack.threads=1','commit','-m','ISOCOPY step1219: '+label],capture_output=True,text=True)
  print(rr.stdout,flush=True)
  if rr.returncode==0:break
  if 'index.lock' not in rr.stderr:raise RuntimeError(rr.stderr)
  time.sleep(1)
 else:raise RuntimeError('INDEX_LOCK_NOT_RELEASED')
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
if __name__=='__main__':checkpoint(sys.argv[1],True)
