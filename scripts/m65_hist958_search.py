from m65_common import *
from m65_hist958_models import *
from m65_readability import features,independent_features
import numpy as np,ctypes as C
LIB=None;POS=None;AT={}
def lib():
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'historical958.dylib'))
  LIB.census958.argtypes=[C.c_void_p]*3+[C.c_int,C.c_double]+[C.c_void_p]*3
  LIB.census_wd958.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_double]+[C.c_void_p]*3
  LIB.recount_wd958.argtypes=[C.c_void_p,C.c_int,C.c_double]+[C.c_void_p]*3
  LIB.recount958.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_double]+[C.c_void_p]*3
  LIB.literal958.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p]
  LIB.encrypt958.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p]
  LIB.audit_actions958.argtypes=[C.c_int,C.c_void_p]
 return LIB
def array(x):return np.ascontiguousarray(x,dtype=np.int32)
def normalize(pt):return[[ABC.index(c)for c in s]for s in pt]
def tables(m):
 global POS
 if POS is None:POS=array([[deck(u,v).index(y)for y in range(83)]for u in range(27)for v in range(27)])
 if m=='WD':return POS,None
 if m not in AT:AT[m]=array([[action(m,d,r)for r in range(27)]for d in range(3)])
 return POS,AT[m]
def literal(m,key,ct):
 flat=array(flatten(ct));key=array(key);out=np.empty(1027,np.int32);assert lib().literal958(flat.ctypes.data,(SURV+['WD']).index(m),key.ctypes.data,out.ctypes.data)==1
 return[''.join(ABC[a]for a in row)for row in split(out.tolist())]
def independent_encrypt(m,key,pt):
 flat=array(flatten(normalize(pt)));key=array(key);out=np.empty(1027,np.int32);lib().encrypt958(flat.ctypes.data,(SURV+['WD']).index(m),key.ctypes.data,out.ctypes.data);return split(out.tolist())
def census(packet,independent=False):
 m=packet['model'];clock('before_recount'if independent else'before_search',model=m);t=time.monotonic();xs=array(flatten(packet['ciphertext']));keys=np.empty((10000,4),np.int32);stats=np.zeros(4,np.uint64);depth=np.zeros(9,np.int32)
 if independent and m=='WD':n=lib().recount_wd958(xs.ctypes.data,10000,900.,keys.ctypes.data,stats.ctypes.data,depth.ctypes.data)
 elif independent:n=lib().recount958(xs.ctypes.data,(SURV+['WD']).index(m),10000,900.,keys.ctypes.data,stats.ctypes.data,depth.ctypes.data)
 else:
  P,A=tables(m)
  if m=='WD':n=lib().census_wd958(xs.ctypes.data,P.ctypes.data,10000,900.,keys.ctypes.data,stats.ctypes.data,depth.ctypes.data)
  else:n=lib().census958(xs.ctypes.data,P.ctypes.data,A.ctypes.data,10000,900.,keys.ctypes.data,stats.ctypes.data,depth.ctypes.data)
 elapsed=time.monotonic()-t;charge(('recount_'if independent else'census_')+m,elapsed)
 return dict(model=m,status='EXHAUSTIVE'if not stats[3]else'INCOMPLETE',domain=int(stats[0]),keys_tested=int(stats[1]),legal=int(stats[2]),cap=int(stats[3]),keys=sorted(keys[:n].tolist()),depths=depth.tolist(),seconds=elapsed)
def solve(packet):
 out=census(packet);m=packet['model'];rows=[];t=time.monotonic()
 for key in out.pop('keys'):
  pt=decode(m,key,packet['ciphertext']);assert pt is not None and encode(m,key,pt)==packet['ciphertext'];rows.append(dict(key=key,plaintext=pt,features=features(normalize(pt))))
 out['candidates']=rows;out['accepted_indices']=[i for i,c in enumerate(rows)if c['features']['accepted_v3']];out['selected']=min(out['accepted_indices'],key=lambda i:(-rows[i]['features']['score'],rows[i]['key']))if out['accepted_indices']else None
 charge('scoring_'+m,time.monotonic()-t);return out
def compare(packet,out):
 other=census(packet,True);m=packet['model'];assert other['status']==out['status']=='EXHAUSTIVE';assert other['domain']==other['keys_tested']==out['domain']==out['keys_tested']==domain(m);assert other['legal']==out['legal']==len(out['candidates']);assert other['keys']==[c['key']for c in out['candidates']];assert other['depths']==out['depths'];t=time.monotonic();chars=0
 for c in out['candidates']:
  pt=literal(m,c['key'],packet['ciphertext']);assert pt==c['plaintext'];assert independent_encrypt(m,c['key'],pt)==packet['ciphertext'];f=independent_features(normalize(pt));assert f['accepted_v3']==c['features']['accepted_v3'];chars+=sum(map(len,pt))
  for k in f:
   if k!='accepted_v3':assert abs(f[k]-c['features'][k])<1e-7
 charge('literal_audit_'+m,time.monotonic()-t)
 return dict(label='PASS',domain=other['domain'],visited=other['keys_tested'],legal=other['legal'],depths=other['depths'],reencrypted_characters=chars,seconds=other['seconds'],independence='Reverse keyword/dial/q/body enumeration; C++ reconstructs keyword naming and action formulas, tracks face-to-site vs production site-to-face. Every key/text/DEPTH955 component and scalar A27v3 feature independently checked.')
