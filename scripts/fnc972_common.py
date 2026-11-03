"""Step972 owned paths, fixed one-worker limits and UTC checkpoints."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/free_naming_crib_972_20261103';G=R/'generated'
for p in [R,G,*[G/n for n in ['tmp','cache','books','inputs','answers','outputs']]]:p.mkdir(parents=True,exist_ok=True)
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[n]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import collections,datetime,hashlib,json,math,random,re,time,subprocess,itertools,functools,ctypes as C
START=datetime.datetime.fromisoformat('2026-11-03T10:34:06+00:00')
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
RULES=['T1','H2','H3','B3','L1','B2'];ALPH={'A27':'abcdefghijklmnopqrstuvwxyz ','A30':'abcdefghijklmnopqrstuvwxyzäöå '}
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def used():return sum(json.loads(s)['seconds']for s in(R/'MACHINE.jsonl').read_text().splitlines())if(R/'MACHINE.jsonl').exists()else 0
def charge(stage,seconds):
 total=used()+seconds
 with(R/'MACHINE.jsonl').open('a')as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=total))+'\n')
 assert total<=12000,'200 machine minutes'
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<14400,'4h awake cap'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,machine_seconds=used(),**kw)
 with(R/'CLOCK.jsonl').open('a')as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True);return row
def stage(name,fn):
 clock(name+'_before');t=time.monotonic()
 try:return fn()
 finally:charge(name,time.monotonic()-t);clock(name+'_checkpoint')
def validate_framing(x):
 assert list(map(len,x))==L
 for i,j,f in TREE:assert x[i][:f]==x[j][:f]and x[i][f]!=x[j][f],(i,j,f)
def strip(s,alpha):return ''.join(c for c in s.lower()if c in ALPH[alpha])
def integers(x):return(C.c_int*len(x))(*x)
def fold():
 paths=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));rows=[]
 for p in paths:
  txt=p.read_text();ledger=ROOT/'notes/IDEAS.md'
  with ledger.open('a')as f:f.write('\n\n'+txt.rstrip()+'\n')
  rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size));p.unlink()
 return rows
def split(x):return[list(x[o:o+n])for o,n in zip(OFF,L)]
def flatten(x):return sum(x,[])
def pattern(x):
 d={};return[d.setdefault(a,len(d))for a in x]
