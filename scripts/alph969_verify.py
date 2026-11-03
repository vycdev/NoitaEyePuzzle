from alph969_common import *
LIB=None
def zero(inp,cap=120,onlybody=-1):
 global LIB
 if LIB is None:LIB=C.CDLL(str(G/'verify3969.dylib'));LIB.verify969.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_double,C.c_void_p,C.c_void_p];LIB.verify969.restype=C.c_ulonglong
 ct=(C.c_int*1027)(*flatten(inp['ciphertext']));st=(C.c_uint64*4)();best=(C.c_int*9)();t=time.monotonic();n=LIB.verify969(ct,len(ALPH[inp['alphabet']]),SHORT.index(inp['model']),onlybody,cap,st,best)
 return dict(label='ZERO_CERTIFIED'if n==0 and not st[2]else'UNKNOWN'if st[2]else'NONZERO',legal_or_superset_legal=int(n),nodes=int(st[0]),labels=int(st[1]),capped=bool(st[2]),best=list(best),seconds=time.monotonic()-t,H3_superset=inp['model']=='H3')
