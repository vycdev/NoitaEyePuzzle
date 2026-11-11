"""Owned synthetic card-puzzle storage; no Eye inputs or shared-file writes."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/tp1305';R=ROOT/'results/tcpartial_1305_20261111'
START=dt.datetime.fromisoformat('2026-11-11T06:29:11+00:00');LIMIT=12600;CAP=360;PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113]
for d in ('tmp','cache','inputs','answers','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True);(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
def clock(stage,solver=False,**kw):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
 event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw))
 if os.environ.get('TP1305_REPLAY')!='1':assert elapsed<LIMIT,'AWAKE_CAP'
 if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed
def checkpoint(stage,**kw):dump('CHECKPOINT_'+stage,dict(utc=utc(),awake_seconds=clock('checkpoint_'+stage),**kw))
def background():
 import ctypes
 try:os.nice(10)
 except PermissionError:pass
 qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
 if qos:qos(9,0)
def child(args,tag,cap,env=None):
 assert LIMIT-clock('launch_'+tag,solver=True)>cap+60,'CLOSEOUT_RESERVE';tick=time.monotonic();ce=os.environ.copy();ce.update(env or {});log=G/'outputs'/(tag+'.log')
 with log.open('w') as fd:
  ch=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT,env=ce)
  event('CHILDREN',dict(event='launch',tag=tag,pid=ch.pid,cap=cap));capped=False
  try:ch.wait(timeout=cap)
  except subprocess.TimeoutExpired:capped=True;ch.kill();ch.wait()
  finally:
   if ch.poll() is None:ch.kill();ch.wait()
 row=dict(event='reap',tag=tag,pid=ch.pid,returncode=ch.returncode,capped=capped,reaped=True,seconds=time.monotonic()-tick,log=pin(log));event('CHILDREN',row);return row
