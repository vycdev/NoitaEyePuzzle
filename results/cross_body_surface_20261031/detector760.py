"""Thin binding to the unedited751 own-detector source, compiled under owned generated/."""
import ctypes,pathlib
P=pathlib.Path(__file__).resolve().parent
class Hit(ctypes.Structure):_fields_=[(x,ctypes.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',ctypes.c_int*83)]
lib=ctypes.CDLL(str(P/'generated/core760.dylib'));lib.discover.argtypes=[ctypes.POINTER(ctypes.c_int),ctypes.POINTER(Hit),ctypes.c_int];lib.discover.restype=ctypes.c_int

def detect(S):
 v=sum(S,[]);a=(ctypes.c_int*len(v))(*v);hs=(Hit*4096)();n=lib.discover(a,hs,4096);assert n>=0
 return [dict(i=h.i,j=h.j,start=h.s,end=h.t,other_start=h.u,other_end=h.v,offset=h.d,length=h.n)for h in hs[:n]]

def own_map(p):return p['H']if'H'in p else detect(p['S'])
