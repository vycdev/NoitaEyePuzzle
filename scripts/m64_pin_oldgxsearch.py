from m64_pin_common import *
from m64_pin_oldgxmodels import *
from m64_pin_basereadability import features,independent_features
import numpy as np,ctypes as C
LIB=None;TABLES={}
def normalize(pt):return[[ABC.index(c)for c in' '.join(re.sub('[^a-z]+',' ',s).split())]for s in pt]
def tables(m):
 if m not in TABLES:
  inv=[]
  for g in gs(m):
   p=permutation(m,g);inv.append([p.index(y)for y in range(83)])
  TABLES[m]=(np.ascontiguousarray(inv,np.int32),np.ascontiguousarray(list(gs(m)),np.int32))
 return TABLES[m]
def solve(packet):
 global LIB
 m=packet['model'];clock('before_full_domain_call',model=m);assert used()+240<9000
 if LIB is None:
  LIB=C.CDLL(str(G/'oldgx956.dylib'));LIB.censusgx955.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_double,C.c_void_p,C.c_void_p,C.c_void_p]
 t=time.monotonic();I,gv=tables(m);xs=np.ascontiguousarray(flatten(packet['ciphertext']),np.int32);keys=np.empty((2000,3),np.int32);stats=np.zeros(4,np.uint64);depth=np.zeros(9,np.int32)
 n=LIB.censusgx955(xs.ctypes.data,old.IDS.index("G1"if m=="GXH"else CFG[m][1]),int(m=="GXH"),I.ctypes.data,gv.ctypes.data,len(gv),2000,120.,keys.ctypes.data,stats.ctypes.data,depth.ctypes.data);rows=[]
 for key in sorted(keys[:n].tolist()):
  pt=decode(m,key,packet['ciphertext']);assert pt is not None,('NATIVE_PARSE_DISAGREES',m,key)
  assert encode(m,key,pt)==packet['ciphertext'];f=features(normalize(pt));rows.append(dict(key=key,plaintext=pt,features=f))
 admitted=[i for i,c in enumerate(rows)if c['features']['accepted_v3']];selected=min(admitted,key=lambda i:(-rows[i]['features']['score'],rows[i]['key']))if admitted else None
 elapsed=time.monotonic()-t;charge('whole_domain_'+m,elapsed)
 return dict(model=m,status='EXHAUSTIVE'if not stats[3]else'INCOMPLETE',domain=int(stats[0]),keys_tested=int(stats[1]),legal=int(stats[2]),cap=int(stats[3]),depths=depth.tolist(),candidates=rows,accepted_indices=admitted,selected=selected,seconds=elapsed,depth_definition='Exact maximum per-body legal extendible physical prefix over the whole key domain; canonical parsing enforced online. A pending audit may reach full prefix length without a complete legal message. Independent bodies, not joint warmup traces.')
def compare(packet,out):
 from m64_pin_oldgxindependent import recount,literal_text,literal_encrypt
 t=time.monotonic();other=recount(packet);assert out['status']==other['status']=='EXHAUSTIVE';assert out['keys_tested']==other['visited']==out['domain']==other['domain'];assert out['depths']==other['depths'],('DEPTH',packet['model'],out['depths'],other['depths'])
 assert[c['key']for c in out['candidates']]==other['keys'];assert len(other['keys'])==out['legal'];chars=0
 for c in out['candidates']:
  pt=literal_text(packet['model'],c['key'],packet['ciphertext']);assert pt==c['plaintext'];assert literal_encrypt(packet['model'],c['key'],pt)==packet['ciphertext'];assert encode(packet['model'],c['key'],pt)==packet['ciphertext'];chars+=sum(map(len,pt))
  f=independent_features(normalize(pt));assert f['accepted_v3']==c['features']['accepted_v3']
  for k in f:
   if k!='accepted_v3':assert abs(f[k]-c['features'][k])<1e-7
 elapsed=time.monotonic()-t;charge('independent_recount_'+packet['model'],elapsed)
 return dict(label='PASS',whole_domain_keys=other['visited'],legal=len(other['keys']),admitted=len(out['accepted_indices']),depths=other['depths'],characters=chars,seconds=elapsed,independence='Python vectorized modular differences and finite parser, inverse-cycle chart construction; no production model imported in enumeration or literal inverse. V3 scalar recount. Production forward re-encryption also required.')
