"""Step921 task-local paths, frozen dependencies and single-thread native adapter."""
import os,sys,json,time,hashlib,datetime,random,math,collections,types,re,ctypes as C,itertools,functools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/b2_eye_crib_20261102';G=R/'generated'
START=datetime.datetime.fromisoformat('2026-11-02T16:53:06+00:00')
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[n]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import numpy as np
L=LENS=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i]) for i in range(9)]
S=ROOT/'results/small_key_solver_20261102';D=ROOT/'results/small_key_gate2_20261102';B=ROOT/'results/small_key_gate_20261102';OLD=ROOT/'results/b2_crib_rung_20261102'
OTHER=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3');O=G/'books';O.mkdir(exist_ok=True)
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
def read(p):return json.loads(Path(p).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False,ensure_ascii=False)+'\n')
def load(name,p):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(Path(p).read_bytes(),str(p),'exec'),m.__dict__);return m
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();assert s<12600,'3.5H_AWAKE_CAP'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,**kw)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True)
def used():return sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines()) if (R/'MACHINE.jsonl').exists() else 0.
def charge(stage,s,**kw):
 total=used()+s;assert total<=4200,'70_MACHINE_MIN_CAP'
 with (R/'MACHINE.jsonl').open('a') as f:f.write(canon(dict(stage=stage,seconds=s,total_seconds=total,**kw))+'\n')
def alphabet(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' '
def normalize(text,A):return ' '.join(re.sub('[^'+alphabet(A)[:-1]+']+',' ',text.lower()).split())
def sequence(text,A):return np.asarray([alphabet(A).index(c) for c in text],np.int32)
def split(xs):return [list(xs[o:o+n]) for o,n in zip(OFF,L)]
def arr(x,typ=np.int32):return np.ascontiguousarray(x,dtype=typ)
def ptr(a):return a.ctypes.data if a is not None else None
BOOKS=read(B/'BOOKS.json');SETS={int(a):v for a,v in BOOKS['sets'].items()}
ENC=load('encoder921',S/'independent898.py');PH=load('physical921',S/'checker898.py')
def filler():
 m=types.ModuleType('common904');m.__dict__.update(globals());sys.modules['common904']=m
 return load('filler921',D/'filler904.py')
def kernel(f):
 m=types.ModuleType('runtime904');m.__dict__.update(globals());m.P=C.c_void_p;m.natural=f.natural;m.LIB=C.CDLL(str(G/'source921.dylib'));sys.modules['runtime904']=m
 return load('null921',D/'nulls904.py')
CALLBACK=C.CFUNCTYPE(None,C.POINTER(C.c_int),C.POINTER(C.c_int))
ROUTES=list(itertools.permutations(range(6)))
@functools.lru_cache(None)
def routewords(A,r):return math.comb(A+5-sum(a>b for a,b in zip(ROUTES[r],ROUTES[r][1:])),6)
def known(crib,shape='OPEN_6'):
 out=[-1]*1027
 for b in ([0] if shape=='OPEN_6' else [0,1,2]):out[OFF[b]:OFF[b]+6]=crib
 return out
class Native:
 def __init__(self):
  self.lib=C.CDLL(str(G/'search921.dylib'));self.current=None;P=C.c_void_p
  for n,args in [('init898',[C.c_int]),('labels919',[P,P,P,P]),('search919',[P,P,P,C.c_int,P,C.c_int,C.c_double,CALLBACK,P]),('eval919',[P,P,P,C.c_int,P,C.c_int,C.c_int,P])]:getattr(self.lib,n).argtypes=args
 def init(self,A):
  if A!=self.current:self.lib.init898(A);self.current=A
 def search(self,cipher,A,crib,cap=120.):
  self.init(A);c=arr(sum(cipher,[]));kn=arr(known(crib));out=np.empty(720*6806*3,np.int32);st=np.zeros(3,np.uint64);t=time.monotonic()
  nl=self.lib.labels919(ptr(c),ptr(kn),ptr(out),ptr(st));labels=out[:3*nl].reshape(-1,3).copy();lt=time.monotonic()-t;hits=[]
  @CALLBACK
  def emit(k,p):hits.append(dict(key=dict(A=A,w=list(k[:6]),mul=k[6],off=k[7]),plaintext=split(list(p[:1027]))))
  stats=np.zeros(3,np.uint64);self.lib.search919(ptr(c),ptr(kn),None,0,ptr(labels),nl,max(0.,cap-lt),emit,ptr(stats));secs=time.monotonic()-t
  expected=sum(routewords(A,int(r)) for r,_,_ in labels);assert bool(stats[2]) or int(stats[0])==expected
  shared=[h for h in hits if all(h['plaintext'][b][:6]==crib for b in [0,1,2])]
  return dict(A=A,seconds=secs,label_seconds=lt,labels=labels.tolist(),label_stats=st.tolist(),expected_words=expected,tested_words=int(stats[0]),capped=bool(stats[2]),count=len(hits),hits=hits,shared_count=len(shared))
