from core752 import *
import ctypes
lib=ctypes.CDLL(str(G/'closure752.dylib'));lib.closure752.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p];_ES={};MAPN={p for e in ES for p in e}
def fast(sites,es=ES):
 key=tuple(map(tuple,es))
 if key not in _ES:_ES[key]=np.array(es,np.int32).reshape(-1,2)
 a=_ES[key];s=np.array(sites,np.int32).reshape(-1,3);o=np.zeros(8,np.int32);lib.closure752(a.ctypes.data,len(a),s.ctypes.data,len(s),o.ctypes.data);v=o.tolist()
 if es is not ES:
  v[2:5]=[0,0,0]
  for i,j,t in sites:v[2+int(OFF[i]+t in MAPN)+int(OFF[j]+t in MAPN)]+=1
 return dict(MERGES=v[0],merge_rank_loss=v[1],map_sides=v[2:5],largest_nonopening=v[5],near_count=v[6],fork_conflicts=v[7])
if __name__=='__main__':
 from site752 import closure_stats,primary,relocate,seed
 t0=time.monotonic();tests=[]
 for z in range(128):
  r=seed('native',z);ss=[(i,j,t) for i,j in Geo.PAIRS for t in range(fork(i,j)+1,min(L[i],L[j])) if r.random()<.02]
  es=ES if z%2 else ES[::2];a=closure_stats(ss,es);b=fast(ss,es);assert a==b,(z,a,b);assert primary(ss,es)==b['MERGES'];tests.append(objsha(b))
 save('NATIVE_CLOSURE_CONTROL.json',dict(status='PASS',cases=128,exact_python_equal=True,includes_halfmap_fullmap=True,source_sha256=sha(P/'closure752.cpp'),tests_hash=objsha(tests),seconds=time.monotonic()-t0));print('PASS',flush=True)
