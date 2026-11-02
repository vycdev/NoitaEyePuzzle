from m62d948_common import *
from m62d948_models import *
from m62d948_readability import features,independent_features
import ctypes as C
import numpy as np
LIB=None;TABLES={}
def array(x,d=np.int32):return np.ascontiguousarray(x,dtype=d)
def tables(m):
 if m not in TABLES:
  pp=[];ii=[]
  for u in range(27):
   for v in range(27):
    D=deck(m,u,v);p=[0]*83;inv=[-1]*83
    for i,y in enumerate(D):p[y]=i
    if m[0]!='D':
     for a,delta in enumerate(increments(m,u,v)):inv[delta]=a
    pp.append(p);ii.append(inv)
  TABLES[m]=(array(pp),array(ii))
 return TABLES[m]
def solve(packet,reverse=False):
 global LIB
 checkpoint('before_recount' if reverse else 'before_solve',model=packet['model']);allowance()
 if LIB is None:
  LIB=C.CDLL(str(G/'census945.dylib'));LIB.census945.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_double,C.c_void_p,C.c_void_p,C.c_void_p]
 m=packet['model'];ct=packet['ciphertext'];P,I=tables(m);xs=array(flatten(ct));ll=array(list(map(len,ct)));cap=10000;n=len(xs)
 keys=np.empty((cap,3),np.int32);pts=np.empty((cap,n),np.int32);stats=np.zeros(4,np.uint64);t0=time.monotonic()
 num=LIB.census945(xs.ctypes.data,ll.ctypes.data,len(ll),IDS.index(m),P.ctypes.data,I.ctypes.data,int(reverse),cap,120,keys.ctypes.data,pts.ctypes.data,stats.ctypes.data)
 rows=[]
 for k,p in zip(keys[:num],pts[:num]):
  pt=split(p.tolist());f=(independent_features if reverse else features)(pt);rows.append(dict(key=k.tolist(),plaintext=pt,features=f))
 rows.sort(key=lambda c:c['key']);accepted=[i for i,c in enumerate(rows) if c['features']['accepted_v3']];selected=min(accepted,key=lambda i:(-rows[i]['features']['score'],rows[i]['key'])) if accepted else None
 elapsed=time.monotonic()-t0;charge('independent_recount' if reverse else 'full_domain_call',elapsed)
 return dict(model=m,status='EXHAUSTIVE' if not stats[3] else 'INCOMPLETE',domain=int(stats[0]),keys_tested=int(stats[1]),legal=int(stats[2]),cap=int(stats[3]),candidates=rows,accepted_indices=accepted,selected=selected,seconds=elapsed)
def compare(packet,out):
 other=solve(packet,True);assert out['status']==other['status']=='EXHAUSTIVE'
 for f in ['domain','keys_tested','legal','cap','accepted_indices']:assert out[f]==other[f],f
 assert [(c['key'],c['plaintext']) for c in out['candidates']]==[(c['key'],c['plaintext']) for c in other['candidates']]
 for c,d in zip(out['candidates'],other['candidates']):
  assert c['features']['accepted_v3']==d['features']['accepted_v3']
  for f in c['features']:
   if f!='accepted_v3':assert abs(c['features'][f]-d['features'][f])<1e-7,(f,c['features'][f],d['features'][f])
  assert encode(packet['model'],c['key'],c['plaintext'])==packet['ciphertext']
 assert out['selected']==other['selected']
 return dict(label='PASS',legal=other['legal'],admitted=len(other['accepted_indices']),independent_direct_key_reconstruction=True,all_legal_key_text_sets_and_features_checked=True,all_legal_keys_physically_reencrypt=True)
