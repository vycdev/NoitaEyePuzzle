"""Step1012 owned puzzle workspace and conservative serial accounting."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/marathon74_gates_1014_20261104';G=R/'generated'
for n in ['tmp','cache','inputs','outputs','books','tables','answers']:(G/n).mkdir(parents=True,exist_ok=True)
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[n]='1'
for n in ['TMPDIR','TMP','TEMP']:os.environ[n]=str(G/'tmp')
os.environ.update(XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
import collections,datetime,hashlib,json,math,random,re,time,subprocess,itertools,functools,unicodedata
START=datetime.datetime.fromisoformat('2026-11-04T12:21:54+00:00')
ALPH={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20]
SHAPES={'A4':[30,30,30,6,11,6,25,25,25]};SHAPE=SHAPES['A4']
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
OFF=[sum(L[:i])for i in range(9)]
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
def validate_framing(x):
 assert list(map(len,x))==L
 for i,j,f in TREE:assert x[i][:f]==x[j][:f]and x[i][f]!=x[j][f],(i,j,f)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
def append(p,x):
 with Path(p).open('a')as f:f.write(canon(x)+'\n')
def pattern(x):
 d={};return[d.setdefault(a,len(d))for a in x]
def elapsed():return(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
MACHINE_ALLOWANCE=120
def check_new(cap=60,reserve=1500):assert elapsed()+MACHINE_ALLOWANCE+cap+reserve<13800,'230 conservative machine minute ceiling, 25 minute closeout reserve'
def clock(stage,**kw):
 x=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),machine_seconds=elapsed()+MACHINE_ALLOWANCE,accounting='all UTC elapsed plus120seconds conservative helper-overlap/setup charge; at most2workers',**kw);append(R/'CLOCK1014.jsonl',x);print(canon(x),flush=True);return x
