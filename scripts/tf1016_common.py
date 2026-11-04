"""Step1016 owned puzzle workspace; serial work and conservative elapsed accounting."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/tolerant_forms_1016_20261104';G=R/'generated'
for n in ['tmp','cache','inputs','outputs','books','tables','answers']:(G/n).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
for k in ['TMPDIR','TMP','TEMP']:os.environ[k]=str(G/'tmp')
os.environ.update(PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
import json,hashlib,datetime,time,subprocess,random,itertools,functools,math,re,collections,resource,unicodedata
START=datetime.datetime.fromisoformat('2026-11-04T14:04:15+00:00')
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
ABC={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '};ALPH=ABC
SHAPES={188:[30,30,30,6,11,6,25,25,25]};SHAPE=SHAPES[188]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def append(p,x):
 with Path(p).open('a')as f:f.write(canon(x)+'\n')
def elapsed():return(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def clock(stage,**kw):
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),conservative_machine_seconds=elapsed(),workers=1,**kw);append(R/'CLOCK1016.jsonl',row);print(canon(row),flush=True);return row
# Charge all elapsed once; no parallel jobs. Research stops at200 minutes,
# leaving20 minutes inside the220 conservative-machine-minute allowance.
def check(cap=60,reserve=1200):assert elapsed()+cap+reserve<13200,'220 machine minutes incl20 closeout; research ends200'
def pattern(x):
 d={};return[d.setdefault(a,len(d))for a in x]
def flatten(x):return sum(x,[])
def split(x):return[list(x[o:o+n])for o,n in zip(OFF,L)]
def validate_framing(x):
 assert list(map(len,x))==L
 for i,j,f in TREE:assert x[i][:f]==x[j][:f]and x[i][f]!=x[j][f],(i,j,f)
