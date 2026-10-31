"""ctypes adapter, input only. Truth export lives in report773.py."""
from common773 import *
import ctypes as C
lib=C.CDLL(str(ROOT/'generated/liblazy773.dylib'))
I=C.c_int;Q=C.c_longlong;IP=C.POINTER(I);QP=C.POINTER(Q)
lib.evaluate773.argtypes=[I,I,I,I,IP,IP,IP,IP,IP,IP,I,I,QP,IP,IP]
lib.random773.argtypes=[I,I,I,I,C.c_uint64,IP]
lib.mutate773.argtypes=[I,I,I,I,IP,IP,IP,IP,C.c_uint64,I,I,IP]
lib.newsearch773.argtypes=[I,I,I,I,C.c_uint64,I];lib.newsearch773.restype=C.c_void_p
lib.deletesearch773.argtypes=[C.c_void_p]
lib.initsearch773.argtypes=[C.c_void_p,IP,IP,IP,IP]
lib.stepsearch773.argtypes=[C.c_void_p,IP,IP,I,I,QP,IP,IP,IP]
def arr(v):return (I*len(v))(*v)
def components(k):return [arr(k['read']),arr(k['S']),arr(flatten(flatten(k['pairs']))),arr(k['F'])]
def unkey(v,p):
 n,a,m,f=[p[x] for x in ('n','a','m','f')];at=0
 def take(s):
  nonlocal at
  z=list(v[at:at+s]);at+=s;return z
 R=take(a);S=take(n);P=[list(zip(*[iter(take(2*m))]*2)) for _ in range(a)];F=take(f);U=[]
 for ps in P:
  u=S.copy()
  for x,y in ps:u[x],u[y]=u[y],u[x]
  U.append(u)
 return dict(n=n,a=a,m=m,read=R,S=S,pairs=P,F=F,actions=U,deck=list(range(n)))
def size(p):return p['a']+p['n']+p['a']*p['m']*2+p['f']
def randkey(p,seed):
 out=(I*size(p))();lib.random773(*(p[x] for x in ('n','a','m','f')),seed,out);return unkey(out,p)
def mutate(k,p,seed,dose=1,kind=-1):
 out=(I*size(p))();done=lib.mutate773(*(p[x] for x in ('n','a','m','f')),*components(k),seed,dose,kind,out)
 if done!=dose:raise ValueError('IMMOBILE_READER_UNIT')
 return unkey(out,p)
class Eval:
 def __init__(self,pk):self.pk=pk;self.p=pk['params'];self.lens=arr(self.p['lengths']);self.ct=arr(flatten(pk['ciphertext']));self.L=len(self.ct)
 def run(self,k,cap=20000,beam=0):
  out=(Q*4)();bind=(I*self.p['n'])();text=(I*self.L)();lib.evaluate773(*(self.p[x] for x in ('n','a','m','f')),self.lens,self.ct,*components(k),cap,beam,out,bind,text)
  return dict(DL=out[0],nodes=out[1],capped=bool(out[2]),D=out[3],binding=list(bind),text=list(text),exact=(not bool(out[2]) or out[0]==self.L) and not beam)
class Search:
 def __init__(self,pk,seed,schedule,initial=None):
  self.e=Eval(pk);self.p=self.e.p;self.ptr=lib.newsearch773(*(self.p[x] for x in ('n','a','m','f')),seed,schedule)
  if initial is not None:lib.initsearch773(self.ptr,*components(initial))
 def close(self):
  if self.ptr:lib.deletesearch773(self.ptr);self.ptr=None
 def step(self,count=1000,cap=20000):
  out=(Q*5)();key=(I*size(self.p))();bind=(I*self.p['n'])();text=(I*self.e.L)();found=lib.stepsearch773(self.ptr,self.e.lens,self.e.ct,cap,count,out,key,bind,text)
  return dict(evaluations=out[0],nodes=out[1],restarts=out[2],best_DL=out[3],score=out[4]), (dict(key=unkey(key,self.p),binding=list(bind),text=list(text)) if found else None)
def complete_key(k,binding):
 used={c for c in binding if c>=0};unused=iter(sorted(set(range(k['n']))-used));b=[next(unused) if c<0 else c for c in binding];deck=[0]*k['n']
 for label,card in enumerate(b):deck[card]=label
 return {**k,'deck':deck}
def legal(k,p):
 n=p['n'];a=p['a'];sites=list(range(n));R=k['read']
 if len(set(R))!=a or not set(R)<=set(k['F']) or len(set(k['F']))!=p['f']:return False
 if sorted(k['deck'])!=sites or sorted(k['S'])!=sites:return False
 for j,ps in enumerate(k['pairs']):
  if len(ps)!=p['m']:return False
  u=k['S'].copy()
  for x,y in ps:
   if x==y or not 0<=x<n or not 0<=y<n:return False
   u[x],u[y]=u[y],u[x]
  if u!=k['actions'][j] or R[j] in [u[r] for r in R]:return False
 return True
