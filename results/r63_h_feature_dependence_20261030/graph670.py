from base670 import *
import ctypes,numpy as np
lib=ctypes.CDLL(str(G/'graph670.dylib'));fn=lib.recount_graph670
ptr=ctypes.POINTER(ctypes.c_int);fn.argtypes=[ptr,ptr,ptr,ptr,ctypes.c_int,ctypes.POINTER(ctypes.c_longlong)];fn.restype=ctypes.c_int

def fastgraph(S,H):
 seq=np.asarray([x for s in S for x in s],dtype=np.int32);lens=np.asarray(list(map(len,S)),dtype=np.int32);meta=np.asarray([[h[k] for k in ('i','j','start','end','other_start','other_end','offset','length')] for h in H],dtype=np.int32).reshape((-1,8));maps=np.full((len(H),83),-1,dtype=np.int32)
 for i,h in enumerate(H):
  for a,b in h['arrows']:maps[i,a]=b
 out=np.zeros(8,dtype=np.int64);rc=fn(seq.ctypes.data_as(ptr),lens.ctypes.data_as(ptr),meta.ctypes.data_as(ptr),maps.ctypes.data_as(ptr),len(H),out.ctypes.data_as(ctypes.POINTER(ctypes.c_longlong)))
 assert rc==0,('graph runtime or map failure',rc,out.tolist());z=dict(zip(('passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures'),map(int,out[:7])));z['closure_status']='AT_LEAST' if z['closures']>=69 else 'EXACT';z['hits']={k:z[k]>=v and not(k=='triangle_agreements' and z['triangle_failures']) for k,v in dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25).items()};z['joint']=all(z['hits'].values());return z
