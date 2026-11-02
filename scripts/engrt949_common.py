"""Step 949 isolated accounting and file utilities; no historical imports."""
import os,sys,json,time,datetime,hashlib,itertools,math,random,ctypes as C,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/engine_redteam_20261102';G=R/'generated'
START=datetime.datetime.fromisoformat(os.environ.get('ENGRT949_START_UTC','2026-11-02T22:57:04+00:00'))
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)]
RULES=['T1','H2','H3','B3','L1','B2'];ROUTES=list(itertools.permutations(range(6)))
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<12600
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with (R/'CLOCK.jsonl').open('a')as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True)
def used():return sum(json.loads(s)['seconds']for s in(R/'MACHINE.jsonl').read_text().splitlines())if(R/'MACHINE.jsonl').exists()else 0
def charge(stage,seconds):
 with(R/'MACHINE.jsonl').open('a')as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=used()+seconds))+'\n')
 assert used()<6000,'NUMERICAL_CAP'
def stage(name,fn):
 clock(name+'_before');t=time.monotonic()
 try:return fn()
 finally:charge(name,time.monotonic()-t);clock(name+'_checkpoint',machine_seconds=used())
def arr(xs):return(C.c_int*len(xs))(*xs)
def split(xs):return[xs[o:o+n]for o,n in zip(OFF,L)]
def alphabet(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå'if A==30 else '')+' '
