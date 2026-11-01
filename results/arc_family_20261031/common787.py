print('787_COMMON_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,json,hashlib,time,datetime,types,copy,math,subprocess
from pathlib import Path
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
START='2026-10-31T23:39:58+00:00'
SAVED784=ROOT/'results/slip_dose_redteam_20261031/generated'
LIB=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/slip_twin_text_20261031/generated')
OLD=LIB
for p in [G,G/'tmp',G/'cache',G/'jobs']:p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='787000000',PYTHONDONTWRITEBYTECODE='1')
sys.path.insert(0,str(D))
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def filehash(p):
 h=hashlib.sha256()
 with open(p,'rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n');tmp.replace(p)
def heartbeat():
 if os.getenv('HEARTBEAT_PATH'):Path(os.environ['HEARTBEAT_PATH']).write_text(str(time.process_time()))
def elapsed():return time.time()-datetime.datetime.fromisoformat(START).timestamp()
def checkpoint(stage,**kw):
 heartbeat();v=dict(stage=stage,utc=utc(),elapsed_awake_s=elapsed(),own_cpu_s=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canonical(v)+'\n')
 write(D/(stage.upper()+'_CHECKPOINT.json'),v);print('787_CHECKPOINT',stage,round(elapsed(),2),flush=True);return v
def relocated(name,path):
 m=types.ModuleType(name);m.__file__=str(D/path.name);sys.modules[name]=m;exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__);return m
def queue(tag,slot,script,args=[]):
 write(G/'jobs'/f'{tag}_{slot}.json',dict(script=script,args=args))
