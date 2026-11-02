"""Step904 local paths, allowlists, clocks and one-worker accounting."""
import os,sys,time,json,hashlib,datetime,random,math,collections,re,ctypes as C,types
from pathlib import Path
R=Path(__file__).resolve().parent; ROOT=R.parents[1]; G=R/'generated'
OLD=ROOT/'results/small_key_gate_20261102'; O=OLD/'generated'; S=ROOT/'results/small_key_solver_20261102'
START=datetime.datetime.fromisoformat('2026-11-02T13:00:40+00:00')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import numpy as np
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i]) for i in range(9)]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
SETS={int(a):b for a,b in json.loads((OLD/'BOOKS.json').read_text())['sets'].items()}
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();assert s<14400,'4h cap'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,monotonic=time.monotonic(),**kw)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True);return row

def charge(stage,seconds,**kw):
 p=R/'MACHINE.jsonl';used=sum(json.loads(x)['seconds'] for x in p.read_text().splitlines()) if p.exists() else 0
 assert used+seconds<=3600,'60min machine cap'
 with p.open('a') as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=used+seconds,**kw))+'\n')
 return used+seconds

def load(name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(Path(path).read_bytes(),str(path),'exec'),m.__dict__);return m

def alphabet(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' '
def sequence(text,A):return np.fromiter(map({c:i for i,c in enumerate(alphabet(A))}.get,text),np.int32)
def split(xs):return [list(xs[o:o+n]) for o,n in zip(OFF,L)]
