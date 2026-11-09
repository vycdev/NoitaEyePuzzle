"""Pinned959 null builder, owned paths and independently audited S2c locks."""
from cs1221_common import *
import ctypes as C
LENGTHS=L;OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
defs(ROOT/'scripts/efrt959_nulls.py',{'pattern','equivalent','independent_blocks','masks','certificate','arr'},globals())
def generate(parent,seed):
 heartbeat('null_builder');hits=independent_blocks(parent);mask,fixed=masks(parent,hits)
 # Preserve every corrected tied coordinate and one-cell borders exactly.
 for cl in read(R/'SKELETON1221.json')['levels']['S2c']:
  for b,t in cl:
   for u in range(max(0,t-1),min(L[b],t+2)):fixed[OFF[b]+u]=1
 lib=C.CDLL(str(G/'null959.dylib'));lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3;out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
 rc=lib.null759(arr(sum(parent,[])),arr(mask),arr(fixed),arr(OFF),arr(L),seed,out,perm,info);assert rc==0,('NULL_BUILD_BLOCKED',seed,rc)
 nu=[list(out[o:o+n])for o,n in zip(OFF,L)];cert=certificate(parent,nu,list(perm),hits);cert['checks']['S2c_raw_locked']=all(nu[b][t]==parent[b][t]for cl in read(R/'SKELETON1221.json')['levels']['S2c']for b,t in cl)
 cert['checks']['S2c_borders_locked']=all(not f or sum(parent,[])[i]==sum(nu,[])[i]for i,f in enumerate(fixed));cert.update(seed=seed,info=list(info),pinned959=True,extra_S2c_fixed=True)
 assert all(cert['checks'].values()),cert;return nu,cert
