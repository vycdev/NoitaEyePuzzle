print('777_LAWS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
from fair777 import *
BUILT=['ARC_SWEEP20','TWIN_ARC20','PERIOD21_MIX']
def cycle_data(law,N):
 if law=='ARC_SWEEP20':lens=[N]
 elif law=='TWIN_ARC20':lens=[(N-1)//2,(N-1)//2,1]
 else:
  q=max(1,N//4);q=q if q%2 else q+1
  if 3*q>=N:q-=2
  lens=[q,q,q,N-3*q]
 Cc=list(range(N));xx=[];yy=[];cycles=[];o=0
 for n in lens:
  cyc=list(range(o,o+n));cycles.append(cyc)
  for i,v in enumerate(cyc):Cc[v]=cyc[(i+1)%n]
  x=cyc[:n-1:2]if n%2 else cyc[::2]
  xx.append(x);yy.append([v for v in cyc if v not in x]);o+=n
 if law=='ARC_SWEEP20':
  X=xx[0];bank=X[:];sx=sorted({X[i%len(X)]for i in range(8,22)});odd=list(range(1,N,2));sy=sorted({odd[i%len(odd)]for i in range(8,22)})
 elif law=='TWIN_ARC20':
  X=sum(xx,[]);bank=[v for pair in itertools.zip_longest(*xx)for v in pair if v is not None];sx=sorted({x[i%len(x)]for x in xx if x for i in range(4,11)});odd_lists=[cyc[1::2]for cyc in cycles[:-1]];sy=sorted({od[i%len(od)]for od in odd_lists if od for i in range(4,10)}|{N-1})
 else:X=sum(xx,[]);bank=[v for pair in itertools.zip_longest(*xx)for v in pair if v is not None];sx=X[:];sy=[v for v in range(N)if v not in X]
 assert len(Cc)==N and sorted(Cc)==list(range(N))and set(Cc[x]for x in X).isdisjoint(X)
 assert set(sx)<=set(X)and set(sy).isdisjoint(X)
 return Cc,X,bank,sx,sy,lens
def make_key(law,base,trial,N=83,A=None):
 A=A or len(base['read']);Cc,X,bank,sx,sy,lens=cycle_data(law,N);assert len(bank)>=A
 rng=np.random.Generator(np.random.PCG64(int(digest([777000000,'key',law,trial,N,A])[:16],16)));actions=[];tapes=[]
 for a in range(A):
  P=list(range(N));pairs=[]
  for support in[sx,sy]:
   vv=rng.permutation(support).tolist();m=min(3,len(vv)//2)
   for j in range(m):x,y=vv[2*j:2*j+2];P[x],P[y]=P[y],P[x];pairs.append([x,y])
  actions.append([Cc[P[p]]for p in range(N)]);tapes.append(pairs)
 k=dict(id=law,kind='IRREG',d=3,deck=base['deck'][:]if N==83 else rng.permutation(N).tolist(),read=bank[:A],S=Cc,actions=actions,tapes=tapes,guard=False,spare=next(v for v in range(N)if v not in X),geometry=dict(N=N,cycles=lens,X=X,bank=bank[:A],support_X=sx,support_Y=sy),key_law='unconditional task777 fixed support; uniform disjoint matching per letter/side; no outcome selection',settling=3)
 assert sorted(k['deck'])==list(range(N))
 return k
def orbit(k):
 seen={0};todo=[0]
 while todo:
  p=todo.pop()
  for U in k['actions']:
   v=U[p]
   if v not in seen:seen.add(v);todo.append(v)
 return len(seen)
def python_codec(k,seq,decode=False):
 Dd=k['deck'][:];q=[-1]*3;out=[];A=len(k['read'])
 for v in seq:
  shift=sum(x+1 for x in q if x>=0);sites=[k['read'][(a+shift)%A]for a in range(A)]
  a=[Dd[x]for x in sites].index(v)if decode else v;c=Dd[sites[a]];out.append(a if decode else c);old=q[0];U=k['S']if old<0 else k['actions'][old];Dd=[Dd[p]for p in U];q=q[1:]+[a]
 return out
def audit_key(k):
 N=len(k['S']);X=set(k['geometry']['X']);bank=set(k['read']);assert len(bank)==len(k['read'])and bank<=X
 for U in [k['S'],*k['actions']]:assert sorted(U)==list(range(N))and set(U[x]for x in X).isdisjoint(X)
 return dict(N=N,A=len(k['read']),no_double_structural=True,injective=True,action_generated_orbit=orbit(k))
