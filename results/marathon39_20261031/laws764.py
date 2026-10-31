"""Odd-orbit safe banks; independent physical decoder is below."""
from common764 import *
BUILT=['TWIN41_R6C3','TWIN41_DIPOLE3','UNEQUAL43_39_R6C3']
def make_key(law,base,trial,N=83,A=None):
 A=A or len(base['read']);rng=np.random.default_rng(int(digest([764000000,'odd_orbit_key',trial,N])[:16],16));C0=list(range(N))
 if N==83:lens=[43,39]if law=='UNEQUAL43_39_R6C3'else[41,41]
 else:
  q=(N-1)//2;q=q if q%2 else q+1;lens=[q,N-1-q]
  if law=='UNEQUAL43_39_R6C3'and lens[0]==lens[1]and lens[1]>=5:lens=[lens[0]+2,lens[1]-2]
 X=[];o=0
 for n in lens:
  for p in range(n):C0[o+p]=o+(p+1)%n
  X.extend(o+p for p in range(0,n-1,2));o+=n
 Y=[p for p in range(N)if p not in X];assert A<=len(X)
 Ps=[];actions=[]
 for a in range(A):
  p=list(range(N))
  for bank in (X,Y):
   order=rng.permutation(bank).tolist();k=min(3,len(bank)//2)
   for j in range(k):x,y=order[2*j:2*j+2];p[x],p[y]=p[y],p[x]
  Ps.append(p);actions.append([C0[x]for x in p])
 deck=base['deck'][:]if N==83 else rng.permutation(N).tolist()
 return dict(id=law,kind='ODD_ORBIT',law=law,d=3,A=A,N=N,deck=deck,read=X[:A],X=X,S=C0,Ps=Ps,actions=actions,orbit_lengths=lens)
DLL=None
def codec(k,seq,physical=False):
 global DLL
 if k.get('kind')!='ODD_ORBIT':return W_original_codec(k,seq,physical)
 if DLL is None:
  DLL=C.CDLL(str(G/'odd764.dylib'));DLL.odd764.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_void_p]
 out=(C.c_int*len(seq))();code=DLL.odd764(R.ints(seq),len(seq),R.ints(k['deck']),R.ints(k['X']),len(k['X']),R.ints(k['S']),R.ints(sum(k['Ps'],[])),k['A'],k['N'],int(k['law']=='TWIN41_DIPOLE3')+2*int(physical),out);assert code==0,(k['id'],code);return list(out)
W_original_codec=W.codec
W.codec=codec

def independent(k,plain,cipher):
 if k.get('kind')!='ODD_ORBIT':
  A=len(k['read']);n=83;inv=np.argsort(np.array(k['actions']+[k['S']],np.int32),axis=1);loc=np.argsort(k['deck']);q=[-1]*k['d'];read=np.array(k['read'])
  for a,c in zip(plain,cipher):
   shift=sum(x+1 for x in q if x>=0);sites=2*((np.arange(A)+shift)%41)if k['kind']=='RAIL'else read[(np.arange(A)+shift)%A]if k['kind']=='IRREG'else read
   assert loc[c]==sites[a];assert int(np.flatnonzero(sites==loc[c])[0])==a
   old=q[0]if q else a;loc=inv[A if old<0 else old,loc]
   if q:q=q[1:]+[a]
  return len(plain)
 A=k['A'];N=k['N'];loc=np.argsort(k['deck']);X=np.array(k['X']);C0=np.array(k['S']);Ps=np.array(k['Ps']);Pinv=np.argsort(Ps,axis=1);identity=np.arange(N);q=[-1]*3;prev=-1
 for t,(a,c)in enumerate(zip(plain,cipher)):
  sites=X[(np.arange(A)+sum(x+1 for x in q if x>=0))%len(X)]
  assert loc[c]==sites[a];decode=np.flatnonzero(sites==loc[c]);assert len(decode)==1 and int(decode[0])==a
  old=q[0];p=Ps[old]if old>=0 else identity
  if k['law']=='TWIN41_DIPOLE3':p=p[Pinv[prev]if prev>=0 else identity]
  U=C0[p];inverse=np.argsort(U);loc=inverse[loc];prev=old;q=q[1:]+[a]
 return len(plain)

def action_orbit(k):
 seen={0};todo=[0]
 while todo:
  p=todo.pop()
  for u in k['actions']+[k['S']]:
   z=u[p]
   if z not in seen:seen.add(z);todo.append(z)
 return len(seen)
