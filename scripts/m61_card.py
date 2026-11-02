"""Pinned core751 detector/algebra; no Eye loader or target values."""
from m61_common import *
import ctypes as C
import numpy as np

class Hit(C.Structure):
 _fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
FLOORS=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)
LIB=None
def card(ct):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'core751.dylib'));LIB.discover.argtypes=[C.c_void_p,C.POINTER(Hit),C.c_int];LIB.algebra.argtypes=[C.c_void_p,C.POINTER(Hit),C.c_int,C.c_void_p]
 a=np.ascontiguousarray(flatten(ct),np.int32);cap=128
 while True:
  hs=(Hit*cap)();n=LIB.discover(a.ctypes.data,hs,cap)
  if n>=0:break
  cap*=2;assert cap<=65536,'FAILED_CONTROL detector cap'
 z=np.empty(8,np.int64);LIB.algebra(a.ctypes.data,hs,n,z.ctypes.data)
 offsets=collections.defaultdict(set)
 for h in hs[:n]:offsets[h.i,h.j].add(h.d)
 out=dict(zip(['passages','extras','closures','closure_status_code','noncommuting','triangle_agreements','triangle_failures','closure_nodes'],map(int,z)))
 out['max_offsets']=max(map(len,offsets.values()),default=0)
 out['hits']={k:out[k]>=v for k,v in FLOORS.items()};out['hits']['triangle_agreements'] &= out['triangle_failures']==0
 out['joint']=all(out['hits'].values());out['doubles']=sum(x==y for b in ct for x,y in zip(b,b[1:]));out['labels']=len(set(flatten(ct)))
 H=[dict(i=h.i,j=h.j,start=h.s,end=h.t,other_start=h.u,other_end=h.v,offset=h.d,length=h.n,arrows=[(i,int(x)) for i,x in enumerate(h.f) if x>=0]) for h in hs[:n]]
 return out,H

def aggregate(rows):
 return dict(n=len(rows),floors={k:dict(floor=v,values=[x[k] for x in rows],hits=sum(x['hits'][k] for x in rows),minimum=min(x[k] for x in rows),maximum=max(x[k] for x in rows)) for k,v in FLOORS.items()},joint=sum(x['joint'] for x in rows),doubles=sum(x['doubles'] for x in rows),labels=[x['labels'] for x in rows])
