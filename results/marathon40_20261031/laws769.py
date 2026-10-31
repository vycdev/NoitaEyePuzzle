"""Frozen three-law screen; unchanged reference keys."""
from base769 import *
BUILT=['COOL_REPEAT3','REPEAT_PARITY3','RECOIL2'];DLL=None
ORIGINAL=W.codec
def make_key(law,base,trial):
 assert law in BUILT;k=dict(base);k.update(id=law,kind='M40',law=law,law_number=BUILT.index(law),N=len(base['S']),d=3 if law!='RECOIL2'else 2);return k

def codec(k,seq,physical=False):
 global DLL
 if k.get('kind')!='M40':return ORIGINAL(k,seq,physical)
 if DLL is None:DLL=C.CDLL(str(G/'laws769.dylib'));DLL.machine769.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p]
 out=(C.c_int*len(seq))();rc=DLL.machine769(R.ints(seq),len(seq),R.ints(k['deck']),R.ints(sum(k['actions'],[])),R.ints(k['S']),len(k['read']),k['N'],k['law_number'],int(physical),out);assert rc==0,(k['id'],rc);return list(out)
W.codec=codec

def independent(k,pt,ct):
 if k.get('kind')!='M40':return ODD.independent(k,pt,ct)
 N=k['N'];M=N//2;A=len(k['read']);loc=np.argsort(k['deck']).tolist();q=[-1]*3
 for a,c in zip(pt,ct):
  repeated=len([x for x in q if x>=0])>len(set(x for x in q if x>=0));perm=list(range(M));shift=0
  if k['law']=='COOL_REPEAT3'and repeated:shift=sum(x+1 for x in q if x>=0)
  if k['law']=='REPEAT_PARITY3':
   for x in range(A):
    if q.count(x)>=2:perm[x%M],perm[(x+1)%M]=perm[(x+1)%M],perm[x%M]
  if k['law']=='RECOIL2':shift=sum(x+1 for x in q[-2:]if x>=0)
  sites=[2*((perm[x]+shift)%M)for x in range(A)];assert loc[c]==sites[a]and sites.index(loc[c])==a
  selected=q[0]if k['law']=='COOL_REPEAT3'and repeated else a;U=k['actions'][selected]if selected>=0 else k['S'];inv=[0]*N
  for p,v in enumerate(U):inv[v]=p
  loc=[inv[p]for p in loc];q=q[1:]+[a]
 return len(pt)
