"""Task-local native adapter, independently checked against Python closure."""
from oc1251_common import *
import ctypes
LIB=ctypes.CDLL(str(G/'oc1251_fast.dylib'))
P=ctypes.POINTER(ctypes.c_int)
LIB.oc1251_survives.argtypes=[P,P,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int]
LIB.oc1251_survives.restype=ctypes.c_int
def array(a):return (ctypes.c_int*len(a))(*a)
class Native:
    def __init__(self,ct,base):
        self.ct=array(sum(ct,[]));self.base=array([pos(c)for e in base for c in e]);self.nb=len(base)
    def __call__(self,ws,holes=()):
        w=array([v for z in ws for v in (z['i'],z['s'],z['j'],z['t'],z['n'])]);h=array([pos(c)for c in holes])
        return bool(LIB.oc1251_survives(self.ct,w,len(ws),self.base,self.nb,h,len(holes)))
