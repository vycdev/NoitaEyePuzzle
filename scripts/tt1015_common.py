"""Step1015 serial puzzle research; all new runtime files stay task-local."""
import sys;sys.dont_write_bytecode=True
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE_R=ROOT/'results/tolerant_windows_1015_20261104'
R=Path(os.environ.get('TT1015_OUTPUT_ROOT',str(BASE_R))).resolve()
if R!=BASE_R and not R.is_relative_to(BASE_R/'generated'):
 raise ValueError('Reproduction writes must remain in step1015 generated storage')
G=R/'generated'
LANE3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
for tc_dir in ['tmp','cache','inputs','outputs','tables','answers','books']:(G/tc_dir).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
for k in ['TMPDIR','TMP','TEMP']:os.environ[k]=str(G/'tmp')
os.environ.update(PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'));sys.dont_write_bytecode=True
import json,hashlib,datetime,time,subprocess,random,itertools,functools,math,re,collections,resource
START=datetime.datetime.fromisoformat('2026-11-04T13:12:25+00:00')
if R!=BASE_R:START=datetime.datetime.now(datetime.timezone.utc)
EXTRA_MACHINE_SECONDS=0.0 # Serial execution only; all elapsed time conservatively charged.
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
ABC={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
SHAPES={151:OPEN,188:[30,30,30,6,11,6,25,25,25],211:[24,24,24,5,9,5,40,40,40],225:[32,32,32,7,12,7,35,34,34]}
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
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),conservative_machine_seconds=elapsed()+EXTRA_MACHINE_SECONDS,workers=1,**kw);append(R/'CLOCK1015.jsonl',row);print(canon(row),flush=True)
 assert elapsed()+EXTRA_MACHINE_SECONDS<12000,'200 machine minute conservative limit'
 return row
def check(cap=60,reserve=1200):assert elapsed()+EXTRA_MACHINE_SECONDS+cap+reserve<12000

# Redirect read-only historical helper imports into this task-owned runtime.
sys.modules["tq1011_common"]=sys.modules[__name__]
