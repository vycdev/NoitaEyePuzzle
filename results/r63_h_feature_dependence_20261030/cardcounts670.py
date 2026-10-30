"""Owned C++ integer counts plus unchanged Python scalar arithmetic and midranks."""
from base670 import *
import ctypes,numpy as np
from graph670 import lib,ptr
fn=lib.recount_counts670;fn.argtypes=[ptr,ptr,ptr,ctypes.c_int,ctypes.POINTER(ctypes.c_longlong)];fn.restype=ctypes.c_int

def fastfeature(p):
 from features670 import rho
 S=p['S'];H=p['H'];seq=np.asarray([x for s in S for x in s],np.int32);lens=np.asarray(list(map(len,S)),np.int32);meta=np.asarray([[h[k] for k in ('i','j','start','end','other_start','other_end','offset','length')] for h in H],np.int32).reshape((-1,8));out=np.zeros(2503,np.int64);assert fn(seq.ctypes.data_as(ptr),lens.ctypes.data_as(ptr),meta.ctypes.data_as(ptr),len(H),out.ctypes.data_as(ctypes.POINTER(ctypes.c_longlong)))==0
 hist=out[:2241].reshape(3,9,83).tolist();z={}
 for mode in range(3):
  pooled=[sum(h[x] for h in hist[mode]) for x in range(83)];n=sum(pooled);z[('flatness','b','bc')[mode]]=(83*sum(v*v for v in pooled)-n*n)/n if n else None
  ew=[[sum(hist[mode][i][x] for i in range(k,9,2)) for x in range(83)] for k in (0,1)];z[('EW_raw','EW_b','EW_bc')[mode]]=rho(*ew)
 for name,n,ss in [('T_b',int(out[2241]),int(out[2242])),('T_bc',int(out[2243]),int(out[2244]))]:z[name]=(6806*ss-n*n)/n if n else None
 body=hist[1];ns=list(map(sum,body));N=sum(ns);center=[[c[a]-n/83 for a in range(83)] for c,n in zip(body,ns)];z['C6']=83*math.fsum(2*center[i][a]*center[j][a] for i in range(9) for j in range(i+1,9) for a in range(83))/N
 hit=out[2245:2309].tolist();opp=out[2309:2373].tolist();first=out[2373:2437].tolist();risk=out[2437:2501].tolist();bins=((0,4),(4,8),(8,16),(16,32),(32,64));c=[sum(hit[a:b]) for a,b in bins];o=[sum(opp[a:b]) for a,b in bins];total=sum(c[:4]);slope=None
 if total and all(o[:4]):
  x=(2.5,6.5,12.5,24.5);y=[math.log((n+.5)/v) for n,v in zip(c,o)];mx=math.fsum(t*w for t,w in zip(x,o))/sum(o[:4]);my=math.fsum(y[i]*o[i] for i in range(4))/sum(o[:4]);slope=math.fsum(o[i]*(x[i]-mx)*(y[i]-my) for i in range(4))/math.fsum(o[i]*(x[i]-mx)**2 for i in range(4))
 early=ratio(sum(first[:4]),sum(risk[:4])) or 0;late=ratio(sum(first[4:8]),sum(risk[4:8])) or 0
 z.update(F_early=ratio(c[0],total),F_late=ratio(c[3],total),slope=slope,E8=ratio(c[0]+c[1],total),P8=ratio(int(out[2502]),int(out[2501])),first_event_H=ratio(late,early),rise=ratio(c[1]/o[1] if o[1] else 0,c[0]/o[0] if o[0] else 0),lag_counts=hit,opportunities=opp,first_counts=first,risk_counts=risk,S2=total);return z
