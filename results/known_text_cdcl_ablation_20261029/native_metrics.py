"""Read-only public CaDiCaL195 counters from the already loaded PySAT library.
No solver memory offsets: exported C++ const accessors and statistics() only.
"""
import ctypes,os,pysolvers
LIB=ctypes.CDLL(pysolvers.__file__)
_capsule_name=ctypes.pythonapi.PyCapsule_GetName
_capsule_name.argtypes=[ctypes.py_object];_capsule_name.restype=ctypes.c_char_p
_capsule_ptr=ctypes.pythonapi.PyCapsule_GetPointer
_capsule_ptr.argtypes=[ctypes.py_object,ctypes.c_char_p];_capsule_ptr.restype=ctypes.c_void_p
_redundant=getattr(LIB,'_ZNK10CaDiCaL1956Solver9redundantEv')
_redundant.argtypes=[ctypes.c_void_p];_redundant.restype=ctypes.c_int64
_statistics=getattr(LIB,'_ZN10CaDiCaL1956Solver10statisticsEv')
_statistics.argtypes=[ctypes.c_void_p];_statistics.restype=None
_FLUSH=ctypes.CDLL(None).fflush;_FLUSH.argtypes=[ctypes.c_void_p];_FLUSH.restype=ctypes.c_int

def pointer(s):return _capsule_ptr(s.cadical,_capsule_name(s.cadical))
def live_learned(s):return _redundant(pointer(s))
def dump_statistics(s,path):
 s.configure({'quiet':0});fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600);old=os.dup(1)
 try:
  _FLUSH(None);os.dup2(fd,1);_statistics(pointer(s));_FLUSH(None)
 finally:os.dup2(old,1);os.close(old);os.close(fd)
