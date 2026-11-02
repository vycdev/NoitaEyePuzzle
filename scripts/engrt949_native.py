"""Task-owned C ABI bridge, no imports of historical modules."""
from engrt949_common import *
HIT=C.CFUNCTYPE(None,C.c_void_p,C.c_void_p)
PROFILE=C.CFUNCTYPE(None,C.c_int,C.c_void_p,C.c_void_p)
EMIT=C.CFUNCTYPE(None,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int)
P=C.c_void_p
class Independent:
 def __init__(self):
  self.lib=C.CDLL(str(G/'enum.dylib'));self.lib.decode949.argtypes=[C.c_int,C.c_int,P,P,P,P];self.lib.encrypt949.argtypes=[C.c_int,C.c_int,P,P,P];self.lib.enumerate949.argtypes=[C.c_int,C.c_int,P,P,C.c_uint64,HIT,PROFILE];self.lib.enumerate949.restype=C.c_uint64
 def decode(self,A,rule,ct,k):
  out=(C.c_int*1027)();d=(C.c_int*9)();ok=self.lib.decode949(A,RULES.index(rule),arr(sum(ct,[])),arr(k),out,d);return split(list(out))if ok else None,list(d)
 def encrypt(self,A,rule,pt,k):
  out=(C.c_int*1027)();self.lib.encrypt949(A,RULES.index(rule),arr(sum(pt,[])),arr(k),out);return split(list(out))
 def search(self,A,rule,ct,keys):
  assert keys==sorted(set(map(tuple,keys)))
  hits=[];profiles=[];errors=[]
  def hit(k,p):
   try:hits.append([list(C.cast(k,C.POINTER(C.c_int))[:8]),list(C.cast(p,C.POINTER(C.c_int))[:1027])])
   except BaseException as e:errors.append(repr(e))
  def prof(d,k,depth):
   try:profiles.append([d,list(C.cast(k,C.POINTER(C.c_int))[:d]),list(C.cast(depth,C.POINTER(C.c_int))[:9])])
   except BaseException as e:errors.append(repr(e))
  t=time.monotonic();count=self.lib.enumerate949(A,RULES.index(rule),arr(sum(ct,[])),arr([v for k in keys for v in k]),len(keys),HIT(hit),PROFILE(prof));assert not errors and count==len(hits)
  return dict(hits=hits,profiles=profiles,seconds=time.monotonic()-t,keys=len(keys))
class Engine:
 def __init__(self,path):
  self.lib=C.CDLL(str(path));self.current=None
  self.lib.init932.argtypes=[C.c_int,C.c_int];self.lib.search932.argtypes=[P,P,C.c_int,P,C.c_int,P,C.c_int,C.c_uint64,C.c_uint64,C.c_double,EMIT,P];self.lib.eval932.argtypes=[P,P,C.c_int,C.c_int,P,C.c_int,P]
 def init(self,A,rule):
  if self.current!=(A,rule):self.lib.init932(A,RULES.index(rule));self.current=(A,rule)
 def search(self,A,rule,ct,labels,fixed,domain,lo,hi):
  self.init(A,rule);hits=[];errors=[]
  def hit(w,m,o,p,eq):
   try:hits.append([list(C.cast(w,C.POINTER(C.c_int))[:6])+[m,o],list(C.cast(p,C.POINTER(C.c_int))[:1027])])
   except BaseException as e:errors.append(repr(e))
  stats=(C.c_uint64*10)();t=time.monotonic();self.lib.search932(arr(sum(ct,[])),arr(sum(labels,[])),len(labels),arr(fixed),domain,None,0,lo,hi,60.0,EMIT(hit),stats)
  assert not errors and not stats[7],('ENGINE_CAP',list(stats),errors)
  return dict(hits=hits,stats=list(stats),seconds=time.monotonic()-t,lo=lo,hi=hi)
 def evaluate(self,A,rule,ct,k):
  self.init(A,rule);out=(C.c_int*1027)();ok=self.lib.eval932(arr(sum(ct,[])),arr(k[:6]),k[6],k[7],None,0,out);return list(out)if ok else None

def signature(hits):return sorted((tuple(k),digest(p))for k,p in hits)
