"""Owned step944 runtime. No automatic Eye or historical-answer access."""
import os, sys, json, time, hashlib, datetime, random, math, itertools, collections, re, ctypes as C, types, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'results/form_templates_20261102'; G=R/'generated'
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']: os.environ[n]='1'
for p in [G/'tmp',G/'cache',G/'books']: p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1'); sys.dont_write_bytecode=True
import numpy as np
START=datetime.datetime.fromisoformat('2026-11-02T21:57:06+00:00')
RULES=['T1','H2','H3','B3','L1','B2']; L=LENS=[98,102,117,101,136,123,118,119,113]; OFF=[sum(L[:i]) for i in range(9)]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i,j in itertools.combinations(range(9),2)]
def read(p): return json.loads(Path(p).read_text())
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x): Path(p).parent.mkdir(parents=True,exist_ok=True); Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def load(name,p):
 m=types.ModuleType(name); m.__file__=str(p); sys.modules[name]=m; exec(compile(Path(p).read_bytes(),str(p),'exec'),m.__dict__); return m
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); assert elapsed<12600,'AWAKE_CAP'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with (R/'CLOCK.jsonl').open('a') as f: f.write(canon(row)+'\n')
 print(canon(row),flush=True); return row
def used(): return sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines()) if (R/'MACHINE.jsonl').exists() else 0.
def charge(stage,s):
 total=used()+s
 with (R/'MACHINE.jsonl').open('a') as f: f.write(canon(dict(stage=stage,seconds=s,total_seconds=total))+'\n')
 assert total<5400,'90_MACHINE_MIN_CAP'
def reserve(s=125): assert used()+s<5350,'MACHINE_RESERVE'
def alphabet(A): return 'abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' '
def normalize(t,A): return ' '.join(re.sub('[^'+alphabet(A)[:-1]+']+',' ',t.lower()).split())
def sequence(t,A): return [alphabet(A).index(c) for c in t]
def arr(x,dtype=np.int32): return np.ascontiguousarray(x,dtype=dtype)
def ptr(x): return x.ctypes.data if x is not None else None
def split(x): return [list(x[o:o+n]) for o,n in zip(OFF,L)]
ROUTES=list(itertools.permutations(range(6)))
def routewords(A,r): return math.comb(A+5-sum(a>b for a,b in zip(ROUTES[r],ROUTES[r][1:])),6)
def known(prefixes,A):
 out=[-1]*1027
 for b,txt in enumerate(prefixes):
  if txt is not None: out[OFF[b]:OFF[b]+len(txt)]=sequence(txt,A)
 return out
def sample(A,seed):
 r=random.Random(seed); return dict(A=A,w=[r.randrange(A) for _ in range(6)],mul=r.randrange(1,83),off=r.randrange(83))
CALLBACK=C.CFUNCTYPE(None,C.POINTER(C.c_int),C.POINTER(C.c_int))
class Native:
 def __init__(self):
  self.lib=C.CDLL(str(G/'engine.dylib')); self.current=None; self.cache={}; P=C.c_void_p
  for n,args in [('init923',[C.c_int,C.c_int]),('labels919',[P,P,P,P]),('search919',[P,P,P,C.c_int,P,C.c_int,C.c_double,CALLBACK,P]),('eval919',[P,P,P,C.c_int,P,C.c_int,C.c_int,P]),('expand923',[P,C.c_int,C.c_int,P,P]),('select923',[P,P,P,P,C.c_int,P])]: getattr(self.lib,n).argtypes=args
 def init(self,A,rule):
  if (A,rule)!=self.current: self.lib.init923(A,RULES.index(rule)); self.current=(A,rule)
 def labels(self,cipher,A,rule,kn):
  self.init(A,rule); ca=arr(sum(cipher,[])); key=(A,digest(cipher)); t=time.monotonic()
  if key not in self.cache:
   out=np.empty(720*6806*3,np.int32); st=np.zeros(3,np.uint64); nl=self.lib.labels919(ptr(ca),None,ptr(out),ptr(st)); self.cache[key]=out[:3*nl].reshape(-1,3).copy()
  base=self.cache[key]; out=np.empty_like(base); kna=arr(kn); n=self.lib.select923(ptr(ca),ptr(kna),ptr(base),ptr(out),len(base),None)
  return out[:n].copy(),time.monotonic()-t
 def search(self,cipher,A,rule,kn,cap=120):
  t=time.monotonic(); labels,lt=self.labels(cipher,A,rule,kn); ca=arr(sum(cipher,[])); ka=arr(kn); hits=[]
  @CALLBACK
  def emit(k,p): hits.append(dict(key=dict(A=A,w=list(k[:6]),mul=k[6],off=k[7]),plaintext=split(list(p[:1027]))))
  st=np.zeros(3,np.uint64); self.lib.search919(ptr(ca),ptr(ka),None,0,ptr(labels),len(labels),max(0,cap-(time.monotonic()-t)),emit,ptr(st))
  expected=sum(routewords(A,int(r)) for r,_,_ in labels); assert st[2] or st[0]==expected
  return dict(A=A,rule=rule,seconds=time.monotonic()-t,label_seconds=lt,labels=labels.tolist(),expected_words=expected,tested_words=int(st[0]),capped=bool(st[2]),count=len(hits),hits=hits)
 def expand(self,k,rule):
  self.init(k['A'],rule); d=np.empty(83,np.int32); a=np.empty(k['A']*83,np.int32); w=arr(k['w']); self.lib.expand923(ptr(w),k['mul'],k['off'],ptr(d),ptr(a)); return dict(deck=d.tolist(),read=[83*i//k['A'] for i in range(k['A'])],S=[(x+1)%83 for x in range(83)],actions=a.reshape(-1,83).tolist())
 def evaluate(self,cipher,k,rule,kn=None):
  self.init(k['A'],rule); out=np.empty(1027,np.int32); ca=arr(sum(cipher,[])); ka=arr(kn) if kn is not None else None; w=arr(k['w']); ok=self.lib.eval919(ptr(ca),ptr(ka),None,0,ptr(w),k['mul'],k['off'],ptr(out)); return split(out.tolist()) if ok else None
def encrypt(pt,k):
 out=[]; A=len(k['read'])
 for text in pt:
  deck=k['deck'][:]; body=[]
  for t,a in enumerate(text):
   idx=(a+sum(x+1 for x in text[max(0,t-3):t]))%A; body.append(deck[k['read'][idx]]); pull=k['S'] if t<3 else k['actions'][text[t-3]]; deck=[deck[x] for x in pull]
  out.append(body)
 return out
def reference():
 m=types.ModuleType('common896'); m.__dict__.update(globals()); sys.modules['common896']=m
 return load('reference944',ROOT/'results/marathon53_20261102/small896.py')
def params(k,rule): return dict(A=k['A'],law=rule,word=k['w'],label_multiplier=k['mul'],label_offset=k['off'],counter=0,table=[])
def kernel():
 m=types.ModuleType('runtime904'); m.__dict__.update(globals()); m.P=C.c_void_p; m.LIB=C.CDLL(str(G/'kernel.dylib')); sys.modules['runtime904']=m
 return load('null944',ROOT/'results/small_key_gate2_20261102/nulls904.py')
def certify(q,parent):
 text=q['ciphertext']; perm=q['receipt']['permutation']; flat=sum(text,[]); old=sum(parent,[])
 assert list(map(len,text))==L and text!=parent
 for b in range(9):
  assert collections.Counter(text[b])==collections.Counter(parent[b]) and all(x!=y for x,y in zip(text[b],text[b][1:]))
 for i,(x,y) in enumerate(zip(old,flat)):
  if q['fixed'][i]: assert y==x
  elif q['mask'][i]: assert y==perm[x]
 for i,j,f in TREE: assert text[i][:f]==text[j][:f] and text[i][f]!=text[j][f]
 if q.get('fixed64'):
  assert all(a[:64]==b[:64] for a,b in zip(text,parent))
 return dict(lengths=True,histograms=True,fixed_openings_and_forks=True,isomorph_blocks_and_borders=True,no_doubles=True,changed=sum(x!=y for x,y in zip(old,flat)),parent_sha256=digest(parent),ciphertext_sha256=digest(text))

def matched_decoy(null,parent,A,seed):
 """Unchanged904 kernel with stronger fixed64 mask, no solver-based redraw.
 The first invocation obtains the pinned discovery mask/border contract;
 the second is the predeclared final draw with every opening64 held fixed.
 """
 q=null.output759(dict(A=A,key=None,ciphertext=parent),seed);fixed=q['fixed'][:]
 for b in range(9):fixed[OFF[b]:OFF[b]+64]=[1]*64
 ca=arr(sum(parent,[]));ma=arr(q['mask']);fi=arr(fixed);st=arr(OFF);le=arr(L);out=np.empty(1027,np.int32);perm=np.empty(83,np.int32);info=np.empty(11,np.int32)
 rc=null.N.null759(ptr(ca),ptr(ma),ptr(fi),ptr(st),ptr(le),seed,ptr(out),ptr(perm),ptr(info));assert rc==0,('FIXED64_NULL_BUILD',rc)
 q.update(ciphertext=split(out.tolist()),fixed=fixed,fixed64=True,receipt=dict(hits=q['receipt']['hits'],info=info.tolist(),permutation=perm.tolist()))
 certify(q,parent);return q
