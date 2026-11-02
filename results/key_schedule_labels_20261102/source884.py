"""Frozen879/759 source plans and models, with no old-module side effects."""
from common884 import *
import numpy as np
PLANS=read(D/'SOURCE_PLANS.json');MODELS=read(D/'SOURCE_MODELS.json')
LIB=C.CDLL(str(G/'source_sampler867.dylib'))
LIB.sample759.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_uint64,C.c_void_p]
MODEL={}
def topology():
 ids=PLANS['SB3L']['ids'];return [[i,j,next(t for t in range(min(L[i],L[j]))if ids[OFF[i]+t]!=ids[OFF[j]+t])]for i,j in itertools.combinations(range(9),2)]
def source(trial,index,kind):
 m=MODELS[index%12];A=m['A'];p=PLANS[kind]
 if index%12 not in MODEL:MODEL[index%12]=np.load(G/f'model_{index%12}.npy')
 logp=MODEL[index%12];ids=np.array(p['ids'],np.int32);neq=np.array(p['neq'],np.int32);cl=np.array(p['clauses'],np.int32);vals=np.empty(len(p['groups']),np.int32)
 seedobj=[762000000,'source',trial,0,'F4']if kind=='FSL'else[759000000,'source',trial,0]
 seed=int.from_bytes(hashlib.sha256(canon(seedobj).encode()).digest()[:8],'little');offs=np.array(OFF,np.int32);lens=np.array(L,np.int32)
 rc=LIB.sample759(A,len(vals),ids.ctypes.data,offs.ctypes.data,lens.ctypes.data,neq.ctypes.data,len(neq),cl.ctypes.data,len(cl),logp.ctypes.data,seed,vals.ctypes.data)
 if rc:raise ValueError(('source',rc))
 flat=vals[ids].tolist();pt=[flat[o:o+n]for o,n in zip(OFF,L)]
 if any(pt[i][s:s+24]==pt[j][s:s+24]for i,j,f in topology()for s in range(f+1,min(L[i],L[j])-23)):raise ValueError('no24')
 assert all(vals[x]!=vals[y]for x,y in p['neq'])
 assert all(any(vals[c[j]]!=vals[c[j+1]]for j in range(0,48,2))for c in p['clauses'])
 return dict(trial=trial,index=index,A=A,pt=pt,language=m['language'],book=m['book'],source_hash=digest(pt),plan_hash=digest(p),seed=seed,kind=kind)
