"""Step 1001 local IO and serial puzzle-research accounting."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/tolerant_crib_1001_20261104';G=R/'generated'
LANE2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
for k in ['TMPDIR','TMP','TEMP']:os.environ[k]=str(G/'tmp')
os.environ.update(PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'));sys.dont_write_bytecode=True
import json,hashlib,datetime,time,subprocess,random,itertools,functools,math,re,collections,resource
START=datetime.datetime.fromisoformat('2026-11-04T05:25:38+00:00')
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
ABC={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
SHAPES={188:[30,30,30,6,11,6,25,25,25],211:[24,24,24,5,9,5,40,40,40],225:[32,32,32,7,12,7,35,34,34]}
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def append(p,x):
 with Path(p).open('a')as f:f.write(canon(x)+'\n')
def elapsed():return (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def clock(stage,**kw):
 status=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip()
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),conservative_machine_seconds=elapsed(),longjob=status,**kw);append(R/'CLOCK1001.jsonl',row);print(canon(row),flush=True)
 assert elapsed()<12000,'200 machine minute conservative serial limit'
 return row
def check(cap=60,reserve=180):assert elapsed()+cap+reserve<12000
