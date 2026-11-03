from alph967_common import *
from alph967_models import domain,gs,permutation,encode,decode
import numpy as np
LIB=None;TABLES={}
def array(x):return np.ascontiguousarray(x,dtype=np.int32)
def census(packet):
 global LIB
 m=packet['model'];alpha=packet['alphabet'];A=len(ALPH[alpha]);t=time.monotonic()
 if LIB is None:
  LIB=C.CDLL(str(G/'census967.dylib'));LIB.census967.argtypes=[C.c_void_p]+[C.c_int]*5+[C.c_void_p]*2+[C.c_int]*2+[C.c_double]+[C.c_void_p]*3
 if m not in TABLES:TABLES[m]=(array([[permutation(m,g).index(y)for y in range(83)]for g in gs(m)]),array(list(gs(m))))
 I,gv=TABLES[m];xs=array(flatten(packet['ciphertext']));keys=np.empty((10000,3),np.int32);st=np.zeros(4,np.uint64);dep=np.zeros(9,np.int32)
 kind={'V1':1,'V2':2,'R1':3,'DG':4}.get(m,0);space=ALPH[alpha].find(' ')+1
 n=LIB.census967(xs.ctypes.data,A,kind,space,1 if m=='D1'else 2 if m=='D2'else 3 if m=='BW'else 0,int(m=='LI'),I.ctypes.data,gv.ctypes.data,len(gv),10000,60.,keys.ctypes.data,st.ctypes.data,dep.ctypes.data)
 return dict(model=m,alphabet=alpha,status='EXHAUSTIVE'if not st[3]else'INCOMPLETE',domain=int(st[0]),visited=int(st[1]),legal=int(st[2]),cap=int(st[3]),keys=sorted(keys[:n].tolist()),depths=dep.tolist(),seconds=time.monotonic()-t)
def solve(packet):
 out=census(packet);rows=[]
 for key in out.pop('keys'):
  pt=decode(packet['model'],key,packet['ciphertext'],packet['alphabet']);assert pt is not None
  assert encode(packet['model'],key,pt,packet['alphabet'])==packet['ciphertext'];rows.append(dict(key=key,plaintext=pt))
 out['candidates']=rows;out['selected']=0 if rows else None
 return out
def tightness(out):
 rows=out['candidates']
 if out['status']!='EXHAUSTIVE':return dict(label='DEFERRED',reason='60s/10000-key cap')
 if not rows:return dict(label='EMPTY',classes=0)
 base=rows[0];maxdiff=0;classes=set()
 for c in rows:
  classes.add(digest(c['plaintext']))
  if c['plaintext']!=base['plaintext']and(c['key'][0]!=base['key'][0]or c['key'][2]!=base['key'][2]):return dict(label='LEGALITY_LOOSE',reason='Different multiplier/chart yields different text')
  if list(map(len,c['plaintext']))!=list(map(len,base['plaintext'])):return dict(label='LEGALITY_LOOSE',reason='Legal alternatives change decoded body lengths')
  n=sum(map(len,base['plaintext']));d=sum(a!=b for a,b in zip(''.join(base['plaintext']),''.join(c['plaintext'])));maxdiff=max(maxdiff,d)
  if d>.02*n:return dict(label='LEGALITY_LOOSE',reason='Reset-offset alternatives exceed 2% named characters',differences=d,characters=n)
  # q changes the first physical code of each reset body only. Require all
  # changed source characters to be contained in that first code's expansion.
  if any(a[2:]!=b[2:]for a,b in zip(base['plaintext'],c['plaintext'])):return dict(label='LEGALITY_LOOSE',reason='Not a local first-token offset equivalence')
 return dict(label='TIGHT',classes=len(classes),maximum_selected_distance=maxdiff,equivalence='same multiplier/chart; reset-offset q only; complete exact replay of every alternative; same lengths; only first-token expansion may differ; <=2% from selected')
