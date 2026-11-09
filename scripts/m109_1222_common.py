"""MARATHON109 owned puzzle utilities. Import never reads an Eye packet."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/m109_1222'; R=ROOT/'results/marathon109_1222_20261109'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TEMP=str(G/'tmp'),TMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PIP_CACHE_DIR=str(G/'cache/pip'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,copy,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-09T06:21:33+00:00');DEADLINE=START+dt.timedelta(seconds=12600)
PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60]
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(q,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(n,x):
 with(R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage):
 e=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();event('CLOCK1222',dict(stage=stage,charged_awake_seconds=e,method='All UTC elapsed charged on owner-declared nonsleeping Mac'));assert e<12600;return e
def disk(stage,launch=True):
 f=shutil.disk_usage(ROOT).free;event('DISK1222',dict(stage=stage,free_bytes=f));assert not launch or f>=6*1024**3,'BELOW_6_GiB';return f
def defs(p,names,ns):
 nodes=[x for x in ast.parse(Path(p).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name in names];assert{x.name for x in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def run(cmd,label,cap=None,not_after=None):
 clock(label);disk('before:'+label);log=G/'logs'/f'{label}.log';tick=time.monotonic();last=tick;why='EXIT'
 with log.open('w')as f:
  p=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy());event('CHILDREN1222',dict(action='launch',pid=p.pid,label=label))
  try:
   while p.poll()is None:
    time.sleep(.5);now=time.monotonic()
    if now-last>=45:
     free=disk('running:'+label,False);last=now
     if free<3*1024**3:why='BELOW_3_GiB';p.terminate();break
    if(cap is not None and now-tick>cap)or dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=20)or(not_after is not None and dt.datetime.now(dt.timezone.utc)>=not_after):why='TIME_LIMIT';p.terminate();break
   try:code=p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();code=p.wait();why+=':OWN_KILL'
  finally:
   if p.poll()is None:p.kill();p.wait()
 event('CHILDREN1222',dict(action='reaped',pid=p.pid,label=label,code=code,seconds=time.monotonic()-tick,reason=why));return dict(code=code,seconds=time.monotonic()-tick,reason=why,log=pin(log))
def checkpoint(label):
 clock('checkpoint:'+label);disk('checkpoint')
 paths=[str(x.relative_to(ROOT))for x in(ROOT/'scripts').glob('m109_1222_*')]+[str(R.relative_to(ROOT))]
 paths +=[str(p.relative_to(ROOT))for p in[ROOT/'notes/MARATHON109_20261109.md',ROOT/'notes/pending/step1222_IDEAS_ROWS.md']if p.exists()]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','MARATHON109 step1222: '+label],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
def pushed(name):
 p=R/(name+'.json');disk('before:pushed_check');assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes()
def pattern(row):
 seen={};return[seen.setdefault(x,len(seen))for x in row]
if __name__=='__main__':checkpoint(sys.argv[1])
