"""Step952 owned paths and conservative machine/awake accounting only."""
import os,sys,json,time,datetime,hashlib,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/a27_eye_run_952_20261103';G=R/'generated'
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[n]='1'
sys.dont_write_bytecode=True
for p in (R,G,G/'tmp',G/'cache',G/'books'):p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n');q.replace(p)
def total_used():return sum(json.loads(s)['seconds']for s in(R/'MACHINE.jsonl').read_text().splitlines())if(R/'MACHINE.jsonl').exists()else 0.
def used():return total_used()-(4800. if globals().get('LEGACY_BUDGET_VIEW',False)else 0.)
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-datetime.datetime.fromisoformat(read(R/'START.json')['utc'])).total_seconds();assert elapsed<14400,'AWAKE_CAP'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,machine_seconds=total_used(),**kw)
 with(R/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row,sort_keys=True),flush=True)
def charge(stage,seconds,**kw):
 total=total_used()+seconds
 with(R/'MACHINE.jsonl').open('a')as f:f.write(json.dumps(dict(stage=stage,seconds=seconds,total_seconds=total,**kw),sort_keys=True)+'\n')
 assert total<=13800,'230_MACHINE_MINUTES_CAP'
def setup():
 import a27_speed946_common as common
 common.G=G
 os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
 return common
sys.modules['a27_eye947_common']=sys.modules[__name__]
