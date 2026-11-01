print('786_FAST_CYCLES_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import pathlib,ctypes as C
D=pathlib.Path(__file__).resolve().parent
LIB=C.CDLL(str(D/'generated/cycles786.dylib'));LIB.cycles786.argtypes=[C.c_void_p,C.c_int,C.POINTER(C.c_int)];LIB.cycles786.restype=C.c_ulonglong

def cycles(hs):
 data=(C.c_int*(len(hs)*5))(*(v for h in hs for v in (h['i'],h['j'],h['offset'],h['start'],h['end'])));overflow=C.c_int();n=int(LIB.cycles786(data,len(hs),C.byref(overflow)));assert not overflow.value,'exact merged-cycle integer overflow';return n
