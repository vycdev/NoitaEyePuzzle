"""Independent chronological face-path census and per-body prefix audit."""
from alph969_common import *
LIB=None
CALL=C.CFUNCTYPE(None,C.c_void_p,C.c_int,C.c_int,C.c_void_p)
def census(inp,cap=120,onlybody=-1,collect=True):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'audit969.dylib'));LIB.audit969.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_double,CALL,C.c_void_p,C.c_void_p];LIB.audit969.restype=C.c_ulonglong
 A=len(ALPH[inp['alphabet']]);ct=(C.c_int*1027)(*flatten(inp['ciphertext']));st=(C.c_uint64*4)();best=(C.c_int*9)();hits=[];errors=[]
 def emit(w,m,o,p):
  if not collect:return
  try:hits.append(dict(key=dict(A=A,w=list(C.cast(w,C.POINTER(C.c_int))[:6]),mul=m,off=o),plaintext=split(list(C.cast(p,C.POINTER(C.c_int))[:1027]))))
  except BaseException as err:errors.append(repr(err))
 cb=CALL(emit);t=time.monotonic();num=LIB.audit969(ct,A,SHORT.index(inp['model']),onlybody,cap,cb,st,best);assert not errors,errors
 return dict(status='INCOMPLETE'if st[2]else'EXHAUSTIVE',legal=int(num),nodes=int(st[0]),labels=int(st[1]),capped=bool(st[2]),depths=list(best),hits=hits,seconds=time.monotonic()-t)
def signature(hits):return sorted((tuple(h['key']['w'])+(h['key']['mul'],h['key']['off']),digest(h['plaintext']))for h in hits)
def compare(inp,out,cap=120):
 other=census(inp,cap);assert other['status']==out['status']=='EXHAUSTIVE',('INDEPENDENT_CAP',inp['model'],other['seconds']);assert signature(other['hits'])==signature(out['hits']),('INDEPENDENT_KEY_SET',inp['model'],len(other['hits']),len(out['hits']))
 return dict(label='PASS',legal=other['legal'],nodes=other['nodes'],seconds=other['seconds'],independence='Separate chronological initial-face path calculation, independently enumerated keyword routes and action formulas; H3 residue classes tested only if a route-compatible word exists.')
