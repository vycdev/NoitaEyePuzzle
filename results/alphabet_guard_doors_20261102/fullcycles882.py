"""All-nine-body cycle count; separate recount admits all nine bodies too."""
from common882 import *
CL9=C.CDLL(str(G/'nine882.dylib'));CL9.full_cycles879.argtypes=[C.c_void_p,C.c_int,C.c_int];CL9.full_cycles879.restype=C.c_uint64
def cycles(w,maximum=9):
 a=[v for h in w for v in h];return int(CL9.full_cycles879((C.c_int*len(a))(*a),len(w),maximum))
def activate():
 import observe882 as O
 import recount882 as R
 O.O.closures=cycles;O.RC.recount_all=R.recount_all
