"""Owned TCHORIZON1266 bookkeeping and foreground own-child limits."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/nh1266';R=ROOT/'results/tchorizon_1266_20261110'
for d in ('tmp','cache','books','frozen','inputs','answers','outputs','replay'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONPYCACHEPREFIX=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time
START=dt.datetime.fromisoformat('2026-11-10T17:11:20+00:00');DEADLINE=START+dt.timedelta(hours=3.5)
PY='/Users/vycdev/eyeloop/venv/bin/python';ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=G/'tmp'/('atomic_'+sha(str(p).encode())+'.tmp');tmp.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=sha(b))
def event(n,x):
 with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,metadata=False):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free;event('CLOCK1266',dict(stage=stage,elapsed=elapsed,free_bytes=free));assert elapsed<12600,'3.5_HOUR_LIMIT'
 if not metadata:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed
def defs(path,names,ns):
 nodes=[n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
def checkpoint(label,ledger=False):
 clock('checkpoint_'+label,True);paths=['.gitignore','scripts/nh1266*','results/tchorizon_1266_20261110','notes/TCHORIZON_20261110.md']
 if ledger:paths+=['notes/IDEAS.md','data/research-map.json','research-map.html']
 if (ROOT/'notes/pending').exists() or subprocess.check_output(['git','ls-files','notes/pending'],text=True).strip():paths+=['notes/pending']
 subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','TCHORIZON1266: '+label],check=True)
 for _ in range(15):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_FAILED')
def launch(tag,p,mode='solve'):
 import ctypes
 clock('call_'+tag);cap=p['cap'];assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+900,'CLOSEOUT_RESERVE_15_MIN'
 ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists();write(ip,p);log=op.with_suffix('.log');tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick)
 lib=ctypes.CDLL('/usr/lib/libproc.dylib');buf=ctypes.create_string_buffer(96);why=None;peak=0
 with log.open('w') as fd:
  child=subprocess.Popen([PY,'-B','scripts/nh1266_solver.py',mode,str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env);event('CHILDREN1266',dict(event='launch',tag=tag,pid=child.pid,cap=cap));last=tick
  try:
   while child.poll() is None:
    got=lib.proc_pidinfo(child.pid,4,0,buf,96)
    if got==96:
     rss=(ctypes.c_uint64*2).from_buffer(buf)[1];peak=max(peak,rss)
     if rss>6*1024**3:why='OWN_RSS_6_GIB';break
    elif child.poll() is None:
     time.sleep(.02)
     if child.poll() is None:why='OWN_MEMORY_MONITOR_UNAVAILABLE';break
    if time.monotonic()-tick>=cap:why='STRICT_INCLUSIVE_TIME_CAP';break
    if time.monotonic()-last>=30:print('RUNNING',tag,round(time.monotonic()-tick,1),flush=True);last=time.monotonic()
    time.sleep(.25)
   if why:child.kill()
   rc=child.wait()
  finally:
   if child.poll() is None:child.kill();child.wait()
 elapsed=time.monotonic()-tick;event('CHILDREN1266',dict(event='reap',tag=tag,pid=child.pid,returncode=rc,reason=why,seconds=elapsed,peak_rss_bytes=peak))
 if why:
  if op.exists():op.rename(op.with_suffix('.late_uncredited.json'))
  capped=dict(status='CAPPED',reason=why,keys=[],seconds=elapsed)
  # Preserve the latest exact partial model if the own child hits its external
  # time/memory cap before writing the final primary top-1 arrays.
  lp=Path(str(op)+'.layers.json')
  if lp.exists():
   entries=read(lp).get('layers',[]);finished=[z for z in entries if z.get('complete')]
   capped['layers']=dict(completed_depth=finished[-1]['depth'] if finished else 0,attempted_depth=entries[-1]['depth'] if entries else 0,retractions=len(read(lp).get('released',[])))
   if finished:
    import numpy as np
    key=finished[-1]['model'];n=len(key['q']);np.save(str(op)+'.names.npy',np.eye(n)[key['q']]);np.save(str(op)+'.marginals.npy',np.eye(n)[np.asarray(key['T'])])
  if not Path(str(op)+'.names.npy').exists():
   import numpy as np
   n=p.get('n',83);a=p.get('a',27)
   for src,dest in [('.soft_names.npy','.names.npy'),('.soft_marginals.npy','.marginals.npy')]:
    fp=Path(str(op)+src)
    if fp.exists():shutil.copyfile(fp,Path(str(op)+dest))
   if not Path(str(op)+'.names.npy').exists():np.save(str(op)+'.names.npy',np.full((n,n),1/n))
   if not Path(str(op)+'.marginals.npy').exists():np.save(str(op)+'.marginals.npy',np.eye(n)[np.tile(np.arange(n),(a,1))])
  write(op,capped)
 assert (rc==0 or why) and op.exists(),(tag,rc,log.read_text()[-4000:])
 out=read(op);row=dict(tag=tag,status=out['status'],keys=len(out['keys']),seconds=elapsed,input=pin(ip),output=pin(op),log=pin(log),peak_rss_bytes=peak)
 print('DONE',tag,out['status'],round(elapsed,3),flush=True);return out,row
