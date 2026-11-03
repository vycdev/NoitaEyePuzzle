"""Complete A30 nominal census and reverse independently reconstructed recount."""
from efrt959_port_common import *
from efrt959_port_models import *
import ctypes as C
import numpy as np
LIB=None;TABLES={}
def array(x):return np.ascontiguousarray(x,dtype=np.int32)
def tables(m):
 if m not in TABLES:
  pp=[];ii=[]
  for u in range(30):
   for v in range(30):
    D=deck(m,u,v);p=[0]*83;inv=[-1]*83
    for j,y in enumerate(D):p[y]=j
    if m[0]!='D':
     deltas=increments(m,u,v);assert len(set(deltas))==30
     for a,delta in enumerate(deltas):inv[delta]=a
    pp.append(p);ii.append(inv)
  TABLES[m]=(array(pp),array(ii))
 return TABLES[m]
def solve(packet,reverse=False):
 global LIB
 t0=time.monotonic();assert used()+125<8400,'NUMERICAL_BUDGET_RESERVE'
 if LIB is None:
  LIB=C.CDLL(str(G/'census954.dylib'));LIB.census954.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_double,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p]
 m=packet['model'];ct=packet['ciphertext'];P,I=tables(m);xs=array(flatten(ct));ll=array(list(map(len,ct)));cap=10000;n=len(xs)
 keys=np.empty((cap,3),np.int32);pts=np.empty((cap,n),np.int32);stats=np.zeros(4,np.uint64);depths=np.zeros((len(ct),1028),np.uint64)
 num=LIB.census954(xs.ctypes.data,ll.ctypes.data,len(ll),IDS.index(m),P.ctypes.data,I.ctypes.data,int(reverse),cap,120,keys.ctypes.data,pts.ctypes.data,stats.ctypes.data,depths.ctypes.data)
 rows=sorted([dict(key=k.tolist(),plaintext=split(p.tolist()))for k,p in zip(keys[:num],pts[:num])],key=lambda x:x['key'])
 elapsed=time.monotonic()-t0;charge('m62a30_'+('recount_'if reverse else'call_')+m,elapsed)
 return dict(model=m,status='EXHAUSTIVE'if not stats[3]else'INCOMPLETE',domain=int(stats[0]),keys_tested=int(stats[1]),legal=int(stats[2]),cap=int(stats[3]),candidates=rows,seconds=elapsed,body_depth_histograms=[{str(j):int(v)for j,v in enumerate(ds)if v}for ds in depths])
def compare(packet,out):
 other=solve(packet,True)
 assert out['status']==other['status']=='EXHAUSTIVE'
 for f in ['domain','keys_tested','legal','cap','candidates','body_depth_histograms']:assert out[f]==other[f],('RECOUNT',f)
 assert out['domain']==out['keys_tested']==74700
 for b,h in enumerate(out['body_depth_histograms']):assert sum(h.values())==74700
 for c in out['candidates']:
  assert encode(packet['model'],c['key'],c['plaintext'])==packet['ciphertext']
  assert decode(packet['model'],c['key'],packet['ciphertext'])==c['plaintext']
 return dict(label='PASS',legal=out['legal'],full_domain=74700,independent_key_reconstruction=True,forward_deck_vs_reverse_face_positions=True,all_keys_physically_reencrypt=True,body_max_depths=[max(map(int,h))for h in out['body_depth_histograms']])
