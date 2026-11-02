"""Step923 owned paths, measured budget, exact adapters; no Eye loader."""
import os,sys,json,time,hashlib,datetime,random,math,collections,types,re,ctypes as C,itertools,functools,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/short_rule_crib_20261102';G=R/'generated';O=G/'books'
START=datetime.datetime.fromisoformat('2026-11-02T17:23:19+00:00')
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[n]='1'
for p in [G/'tmp',G/'cache',O]:p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import numpy as np
L=LENS=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)]
RULES=['T1','H2','H3','B3','L1'];S=ROOT/'results/small_key_solver_20261102';D=ROOT/'results/small_key_gate2_20261102';B=ROOT/'results/small_key_gate_20261102';OLD=ROOT/'results/b2_crib_rung_20261102';MENUROOT=ROOT/'results/b2_eye_crib_20261102'
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5)for i,j in itertools.combinations(range(9),2)]
def read(p):return json.loads(Path(p).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False,ensure_ascii=False)+'\n')
def load(name,p):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(Path(p).read_bytes(),str(p),'exec'),m.__dict__);return m
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();assert s<14400,'4H_AWAKE_CAP'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,**kw)
 with(R/'CLOCK.jsonl').open('a')as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True)
def used():return sum(json.loads(x)['seconds']for x in(R/'MACHINE.jsonl').read_text().splitlines())if(R/'MACHINE.jsonl').exists()else 0.
def charge(stage,s,**kw):
 total=used()+s
 with(R/'MACHINE.jsonl').open('a')as f:f.write(canon(dict(stage=stage,seconds=s,total_seconds=total,**kw))+'\n')
 assert total<6000,'100_MACHINE_MIN_CAP'
def reserve(s=120):assert used()+s<5900,'MACHINE_RESERVE'
def alphabet(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå'if A==30 else '')+' '
def normalize(t,A):return ' '.join(re.sub('[^'+alphabet(A)[:-1]+']+',' ',t.lower()).split())
def sequence(t,A):return [alphabet(A).index(c)for c in t]
def split(xs):return[list(xs[o:o+n])for o,n in zip(OFF,L)]
def arr(x,typ=np.int32):return np.ascontiguousarray(x,dtype=typ)
def ptr(a):return a.ctypes.data if a is not None else None
ROUTES=list(itertools.permutations(range(6)))
@functools.lru_cache(None)
def routewords(A,r):return math.comb(A+5-sum(a>b for a,b in zip(ROUTES[r],ROUTES[r][1:])),6)
def known(crib,shared=False):
 out=[-1]*1027
 for b in([0,1,2]if shared else[0]):out[OFF[b]:OFF[b]+len(crib)]=crib
 return out
CALLBACK=C.CFUNCTYPE(None,C.POINTER(C.c_int),C.POINTER(C.c_int))
class Native:
 def __init__(self,path=None):
  self.lib=C.CDLL(str(path or G/'search923.dylib'));self.current=None;self.cache={};P=C.c_void_p
  for n,args in [('init923',[C.c_int,C.c_int]),('init898',[C.c_int]),('labels919',[P,P,P,P]),('search919',[P,P,P,C.c_int,P,C.c_int,C.c_double,CALLBACK,P]),('eval919',[P,P,P,C.c_int,P,C.c_int,C.c_int,P]),('expand923',[P,C.c_int,C.c_int,P,P]),('select923',[P,P,P,P,C.c_int,P])]:
   if hasattr(self.lib,n):getattr(self.lib,n).argtypes=args
 def init(self,A,rule):
  if(A,rule)!=self.current:
   if hasattr(self.lib,'init923'):self.lib.init923(A,RULES.index(rule))
   else:self.lib.init898(A)
   self.current=(A,rule)
 def labels(self,cipher,A,rule,kn=None):
  self.init(A,rule);ca=arr(sum(cipher,[]));key=(A,digest(cipher));t=time.monotonic()
  if key not in self.cache:
   out=np.empty(720*6806*3,np.int32);st=np.zeros(3,np.uint64);nl=self.lib.labels919(ptr(ca),None,ptr(out),ptr(st));self.cache[key]=(out[:3*nl].reshape(-1,3).copy(),st.tolist())
  base,st=self.cache[key];out=np.empty_like(base)
  if kn is None:return base.copy(),st,time.monotonic()-t
  kna=arr(kn);n=self.lib.select923(ptr(ca),ptr(kna),ptr(base),ptr(out),len(base),None);return out[:n].copy(),st,time.monotonic()-t
 def search(self,cipher,A,rule,crib=None,cap=120,kn=None):
  t=time.monotonic();kn=known(crib)if kn is None and crib is not None else kn
  labels,st,lt=self.labels(cipher,A,rule,kn);c=arr(sum(cipher,[]));kna=arr(kn)if kn is not None else None;hits=[]
  @CALLBACK
  def emit(k,p):hits.append(dict(key=dict(A=A,w=list(k[:6]),mul=k[6],off=k[7]),plaintext=split(list(p[:1027]))))
  stats=np.zeros(3,np.uint64);self.lib.search919(ptr(c),ptr(kna),None,0,ptr(labels),len(labels),max(0,cap-(time.monotonic()-t)),emit,ptr(stats))
  expected=sum(routewords(A,int(r))for r,_,_ in labels);assert bool(stats[2])or int(stats[0])==expected
  shared=[h for h in hits if crib is not None and all(h['plaintext'][b][:len(crib)]==crib for b in[0,1,2])]
  return dict(A=A,rule=rule,seconds=time.monotonic()-t,label_seconds=lt,labels=labels.tolist(),base_label_stats=st,expected_words=expected,tested_words=int(stats[0]),capped=bool(stats[2]),count=len(hits),shared_count=len(shared),hits=hits,rejection_stage='WARMUP'if not len(labels)else'FULL_KEY')
 def expand(self,k,rule):
  self.init(k['A'],rule);d=np.empty(83,np.int32);a=np.empty(k['A']*83,np.int32);wa=arr(k['w']);self.lib.expand923(ptr(wa),k['mul'],k['off'],ptr(d),ptr(a));return dict(deck=d.tolist(),read=[83*i//k['A']for i in range(k['A'])],S=[(x+1)%83 for x in range(83)],actions=a.reshape(-1,83).tolist(),d=3,kind='IRREG',guard=False)
 def evaluate(self,cipher,k,rule,kn=None):
  self.init(k['A'],rule);out=np.empty(1027,np.int32);ca=arr(sum(cipher,[]));ka=arr(kn)if kn is not None else None;wa=arr(k['w']);ok=self.lib.eval919(ptr(ca),ptr(ka),None,0,ptr(wa),k['mul'],k['off'],ptr(out));return split(out.tolist())if ok else None

def filler():
 m=types.ModuleType('common904');m.__dict__.update(globals());m.sequence=lambda t,A:arr(sequence(t,A));sys.modules['common904']=m;return load('filler923',D/'filler904.py')
def kernel(f):
 m=types.ModuleType('runtime904');m.__dict__.update(globals());m.P=C.c_void_p;m.natural=f.natural;m.LIB=C.CDLL(str(G/'source923.dylib'));sys.modules['runtime904']=m;return load('null923',D/'nulls904.py')
def marathon():
 # Pure encoder module has no execution entry point; all original output paths
 # remain unused. Import cache writes are disabled.
 mdir=ROOT/'results/marathon53_20261102';sys.path.insert(0,str(mdir));a=load('small923_reference',mdir/'small896.py');b=load('rebuild923_reference',mdir/'rebuild896.py');return a,b

def params(k,rule):return dict(A=k['A'],law=rule,word=k['w'],label_multiplier=k['mul'],label_offset=k['off'],counter=0,table=[])
def sample(A,seed):
 r=random.Random(seed);return dict(A=A,w=[r.randrange(A)for _ in range(6)],mul=r.randrange(1,83),off=r.randrange(83))
def encrypt(pt,k):
 out=[];A=len(k['read'])
 for text in pt:
  deck=k['deck'][:];body=[]
  for t,a in enumerate(text):
   idx=(a+sum(x+1 for x in text[max(0,t-3):t]))%A;body.append(deck[k['read'][idx]]);pull=k['S']if t<3 else k['actions'][text[t-3]];deck=[deck[x]for x in pull]
  out.append(body)
 return out
