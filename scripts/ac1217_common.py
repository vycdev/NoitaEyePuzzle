"""Owned ATLASCARRY puzzle utilities. No Eye parsing on import."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/atlascarry_1217_20261109';G=ROOT/'generated/ac1217'
for p in (R,G,*[G/x for x in ('tmp','cache','books','inputs','answers','outputs','logs')]):p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-09T04:56:15+00:00');DEADLINE=START+dt.timedelta(hours=4)
PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60]
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);q=p.with_suffix(p.suffix+'.tmp');p.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(q,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(n,x):
 with (R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();event('CLOCK1217',dict(stage=stage,awake_seconds=elapsed,method='Conservative UTC elapsed on nonsleeping Mac'));assert elapsed<14400,'FOUR_HOUR_CAP';return elapsed
def disk(stage,launch=True):
 free=shutil.disk_usage(ROOT).free;event('DISK1217',dict(stage=stage,free_bytes=free));
 if launch:assert free>=5*1024**3,'DISK_BELOW_5_GiB'
 return free
def run(cmd,label,cap=None):
 clock(label);disk('before:'+label);log=G/'logs'/f'{label}.log';tick=time.monotonic();last=tick;reason='EXIT'
 with log.open('w')as f:
  p=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy());event('CHILDREN1217',dict(label=label,pid=p.pid,action='launch',cmd=cmd))
  try:
   while p.poll()is None:
    time.sleep(.5);now=time.monotonic()
    if now-last>=30:
     free=disk('running:'+label,False);last=now
     if free<3*1024**3:reason='DISK_BELOW_3_GiB';p.terminate();break
    if (cap is not None and now-tick>cap)or dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=20):reason='CALL_OR_AWAKE_CAP';p.terminate();break
   try:code=p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();code=p.wait();reason+=':KILL_OWN_CHILD'
  finally:
   if p.poll()is None:p.kill();p.wait()
 event('CHILDREN1217',dict(label=label,pid=p.pid,action='reaped',code=code,seconds=time.monotonic()-tick,reason=reason));return dict(code=code,seconds=time.monotonic()-tick,log=pin(log),reason=reason)
def checkpoint(label,ledger=False):
 clock('checkpoint:'+label);paths=[str(p.relative_to(ROOT))for p in (ROOT/'scripts').glob('ac1217_*')]+[str(R.relative_to(ROOT)),'notes/ATLASCARRY_20261109.md','.gitignore']
 if ledger:paths+=['notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending']
 paths=[p for p in paths if (ROOT/p).exists()];subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','ATLASCARRY step1217: '+label],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
def defs(path,names,ns=None):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals()if ns is None else ns)
if __name__=='__main__':checkpoint(sys.argv[1],True)
