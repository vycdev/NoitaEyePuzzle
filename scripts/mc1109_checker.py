"""Exact common-word tuple relations with naming and tier-B propagation."""
from mc1109_models import *
import ctypes
import numpy as np

def build():
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/mc1109_native.cpp'),'-o',str(G/'multicard.dylib')],check=True)
class Multi:
 def __init__(self,m,T=136,W=136):
  self.m=m;self.lib=ctypes.CDLL(str(G/'multicard.dylib'))
  self.lib.mc_create.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int];self.lib.mc_create.restype=ctypes.c_void_p
  self.lib.mc_destroy.argtypes=[ctypes.c_void_p]
  self.lib.mc_check.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_void_p]
  self.lib.mc_info.argtypes=[ctypes.c_void_p,ctypes.c_void_p]
  self.lib.mc_has.argtypes=[ctypes.c_void_p]+[ctypes.c_int]*7
  a=np.array(m['bank'],dtype=np.int32);b=np.array(sum(m['actions'],[]),dtype=np.int32);tick=time.perf_counter()
  self.ptr=self.lib.mc_create(m['n'],m['A'],a.ctypes.data,b.ctypes.data,T,W);self.build_seconds=time.perf_counter()-tick
 def close(self):
  if self.ptr:self.lib.mc_destroy(self.ptr);self.ptr=None
 def check(self,packet,order=3):
  x=np.array(sum(packet,[]),dtype=np.int32);y=np.array(list(map(len,packet)),dtype=np.int32);out=np.zeros(7,dtype=np.int64);tick=time.perf_counter()
  self.lib.mc_check(self.ptr,x.ctypes.data,y.ctypes.data,len(packet),order,out.ctypes.data)
  z=dict(zip(['tier','glyph','body','clock','rounds','naming_sum','tuple_calls'],map(int,out)));z.update(status='EMPTY'if z['tier']else'OPEN',seconds=time.perf_counter()-tick,necessary_relaxation=True);return z
 def info(self):
  out=np.zeros(200000,dtype=np.int32);n=self.lib.mc_info(self.ptr,out.ctypes.data)
  return[dict(zip(['k','d1','d2','saturation','stored_clocks'],map(int,out[5*i:5*i+5])))for i in range(n)]
 def has(self,k,d1,d2,t,x,y,z=-1):return bool(self.lib.mc_has(self.ptr,k,d1,d2,t,x,y,z))
