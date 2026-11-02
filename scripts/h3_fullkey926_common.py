"""Step926 isolated synthetic runtime and unchanged step917 A27 v3 scorer."""
import os,sys,json,time,signal,datetime,hashlib,subprocess,random,math,collections,re,itertools,ctypes as C,types,functools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/h3_fullkey_20261102';G=R/'generated';O=G/'pins/books';D904=G/'pins/904';D917=ROOT/'results/small_key_longjob_20261102'
START=datetime.datetime.fromisoformat('2026-11-02T18:34:43+00:00')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
for p in [G/'tmp',G/'cache']:p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import numpy as np
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i]) for i in range(9)]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
SETS={27:{'T':[11,84],'C':[98,2701,345],'H':[174,768],'P':[]}}
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n');q.replace(p)
def load(name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(Path(path).read_bytes(),str(path),'exec'),m.__dict__);return m
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();assert s<12600,'3.5h awake cap'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,monotonic=time.monotonic(),**kw)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True);return row
def charge(stage,seconds,**kw):
 p=R/'MACHINE.jsonl';used=sum(json.loads(x)['seconds'] for x in p.read_text().splitlines()) if p.exists() else 0
 with p.open('a') as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=used+seconds,**kw))+'\n')
 assert used+seconds<=2700,'45 machine minutes cap';return used+seconds
def alphabet(A):assert A==27;return 'abcdefghijklmnopqrstuvwxyz '
def sequence(text,A):return np.fromiter(map({c:i for i,c in enumerate(alphabet(A))}.get,text),np.int32)
def split(xs):return [list(xs[o:o+n]) for o,n in zip(OFF,L)]
def arr(x,dtype=np.int32):return np.ascontiguousarray(x,dtype=dtype)
def ptr(x):return None if x is None else x.ctypes.data
P=C.c_void_p
# Inject only path/basic utility bindings. The original feature, model, source,
# salad and filler functions are executed byte-for-byte, with local data paths.
m=types.ModuleType('common917');m.__dict__.update(globals());sys.modules['common917']=m
if not (G/'source759.dylib').exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(D904/'source759_904.cpp'),'-o',str(G/'source759.dylib')],check=True)
for name in ['filler917','source917','salad917','readability917','adversaries917']:
 load(name,D917/(name+'.py'))
from readability917 import features_v3,accepts_v3,models,natural,book,Book,BOOKCACHE,TOPO
from source917 import gibbs
from salad917 import salad
from adversaries917 import validate_plan
RULE=read(D917/'READABILITY_FREEZE.json')['rules']['27']
BASE=read(D904/'CALIBRATION.json')['rules']['27']
assert sha(D917/'READABILITY_V3.md')=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
ROUTES=list(itertools.permutations(range(6)))
@functools.lru_cache(None)
def routecount(domain,r,fixed):
 route=ROUTES[r]
 @functools.lru_cache(None)
 def visit(d,lo):
  if d==6:return 1
  j=route[d];low=lo+(d>0 and route[d-1]>j)
  if fixed[j]>=0:return visit(d+1,fixed[j]) if low<=fixed[j]<domain else 0
  return sum(visit(d+1,x) for x in range(low,domain))
 return visit(0,0)
def countwords(labels,fixed,domain=27):return sum(routecount(domain,int(r),tuple(fixed)) for r,_,_ in labels)
def key(seed):
 r=random.Random(seed);return dict(A=27,w=[r.randrange(27) for _ in range(6)],mul=r.randrange(1,83),off=r.randrange(83))
