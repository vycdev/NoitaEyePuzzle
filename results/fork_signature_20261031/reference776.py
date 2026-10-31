print('776_REFERENCE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from native776 import *
DLL.inverse776.argtypes=DLL.encrypt776.argtypes;DLL.inverse776.restype=C.c_int
MASK64=(1<<64)-1
class RNG:
 def __init__(self,x):self.x=x&MASK64
 def next(self):
  self.x=(self.x+0x9e3779b97f4a7c15)&MASK64;z=self.x;z=((z^(z>>30))*0xbf58476d1ce4e5b9)&MASK64;z=((z^(z>>27))*0x94d049bb133111eb)&MASK64;return z^(z>>31)
 def below(self,n):return self.next()%n

def replay_source(book,mask,S,seed,z):
 f,end=mask['fork'],mask['end'];A=len(book['alphabet']);r=RNG(seed+z*0xd1342543de82ef95);at=r.below(len(book['tokens'])-end);left=book['tokens'][at:at+end+1].tolist();right=left[:];bits=sum(1<<t for t in S);r=RNG(seed^((z+1)*0xa0761d6478bd642f&MASK64)^(bits*0xe7037ed1a0b428db&MASK64))
 for t in S:
  ctx=0
  for j in range(t-3,t):ctx=ctx*A+(A-1 if j<0 else right[j])
  pp=book['freq'][ctx*A:(ctx+1)*A].copy();pp[left[t]]=0;total=int(pp.sum())
  if not total:
   a=r.below(A-1);right[t]=a+(a>=left[t]);continue
  u=r.below(total)
  for a,p in enumerate(pp):
   u-=int(p)
   if u<0:right[t]=a;break
 return at,left,right

def scan(leftcipher,rightcipher,mask):
 f,end=mask['fork'],mask['end'];observed=''.join('='if x==y else'!'for x,y in zip(leftcipher[f:end+1],rightcipher[f:end+1]));prefix=[]
 for r in mask['runs']:prefix.append(observed[:r['end']-f+1]==mask['mask'][:r['end']-f+1])
 return observed==mask['mask'],prefix,observed

def inverse(n,pt):
 p=I(pt);out=I([0]*len(pt));assert DLL.inverse776(*n.args,p.ctypes.data,len(pt),out.ctypes.data)==0;return out.tolist()
