print('776_NATIVE_ADAPTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common776 import *
import numpy as np
DLL=C.CDLL(str(G/'core776.dylib'))
DLL.encrypt776.argtypes=[C.c_int]*6+[C.c_void_p]*5+[C.c_int,C.c_void_p,C.c_int,C.c_void_p]
DLL.fullpair776.argtypes=[C.c_int]*6+[C.c_void_p]*5+[C.c_int]+[C.c_void_p]*2+[C.c_int]+[C.c_void_p]*2
DLL.codec759.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*4+[C.c_void_p]
DLL.census776.argtypes=[C.c_int]*6+[C.c_void_p]*5+[C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_uint64,C.c_int]+[C.c_void_p]*2+[C.c_int]+[C.c_void_p]*3
DLL.census776.restype=C.c_uint64
I=lambda x:np.ascontiguousarray(x,dtype=np.int32)
U=lambda x:np.ascontiguousarray(x,dtype=np.uint64)
class Native:
 def __init__(self,k):
  self.k=k;self.N=len(k['deck']);self.A=len(k['read']);self.d=k['d'];self.kind={'K0':0,'RAIL':1,'QT':2,'IRREG':2,'LF4':3,'ODD_ORBIT':4}[k['kind']]
  self.arr=[I(k[x])for x in ['deck','read','actions','S']]+[I(k.get('X',k['read']))]
  self.args=[self.N,self.A,self.d,self.kind,int(k.get('guard',False)),k.get('spare',self.N-1)]+[x.ctypes.data for x in self.arr]+[len(self.arr[-1])]
 def encode(self,pt):
  p=I(pt);out=np.zeros(len(p),np.int32);DLL.encrypt776(*self.args,p.ctypes.data,len(p),out.ctypes.data);return out.tolist()
 def reference759(self,pt):
  assert self.kind<=2
  p=I(pt);out=np.zeros(len(p),np.int32);z=DLL.codec759(p.ctypes.data,len(p),*[x.ctypes.data for x in self.arr[:4]],self.A,self.d,self.kind,0,out.ctypes.data);assert z==0;return out.tolist()
 def census(self,b,mask,sets,seed,draws,hitcap=0):
  f,end=mask['fork'],mask['end'];mm=I([x=='='for x in mask['mask']]);ss=U([sum(1<<x for x in s)for s in sets]);ee=I([r['end']for r in mask['runs']]);counts=np.zeros((len(sets),len(ee)),np.uint64);hd=np.zeros(max(1,hitcap),np.uint64);left=np.zeros((max(1,hitcap),end+1),np.int32);right=np.zeros_like(left)
  hits=DLL.census776(*self.args,b['tokens'].ctypes.data,len(b['tokens']),b['freq'].ctypes.data,f,end,mm.ctypes.data,ss.ctypes.data,len(ss),ee.ctypes.data,len(ee),seed,draws,counts.ctypes.data,hd.ctypes.data,hitcap,left.ctypes.data,right.ctypes.data,None)
  return counts,int(hits),[(int(hd[j])//len(ss),int(hd[j])%len(ss),left[j].tolist(),right[j].tolist())for j in range(min(hits,hitcap))]
def books():
 out=[]
 for b in load(G/'books.json'):
  A=len(b['alphabet']);tok=I([b['alphabet'].index(c)for c in b['text']]);freq=np.zeros(A**4,np.int32)
  # Public contiguous order3 counts. Sparse contexts back off only if unequal alternatives have zero count.
  for j in range(3,len(tok)):freq[((int(tok[j-3])*A+int(tok[j-2]))*A+int(tok[j-1]))*A+int(tok[j])]+=1
  out.append(dict(**{k:v for k,v in b.items()if k!='text'},tokens=tok,freq=freq))
 return out

def oddkey(base,t):
 # Byte-for-byte law764 formula, executed without importing its task runtime.
 N=83;A=len(base['read']);rng=np.random.default_rng(int(digest([764000000,'odd_orbit_key',t,N])[:16],16));C0=list(range(N));X=[];o=0
 for n in [41,41]:
  for p in range(n):C0[o+p]=o+(p+1)%n
  X.extend(o+p for p in range(0,n-1,2));o+=n
 Y=[p for p in range(N)if p not in X];Ps=[];actions=[]
 for a in range(A):
  p=list(range(N))
  for bank in (X,Y):
   order=rng.permutation(bank).tolist();k=min(3,len(bank)//2)
   for j in range(k):x,y=order[2*j:2*j+2];p[x],p[y]=p[y],p[x]
  Ps.append(p);actions.append([C0[x]for x in p])
 return dict(id='TWIN41_R6C3',kind='ODD_ORBIT',law='TWIN41_R6C3',d=3,A=A,N=N,deck=base['deck'][:],read=X[:A],X=X,S=C0,Ps=Ps,actions=actions,orbit_lengths=[41,41])
