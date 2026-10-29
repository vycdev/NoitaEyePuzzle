"""Exact conditional relative-deck moments; no ciphertext input files."""
import os
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[v]='1'
import numpy as np
N=83;A=30;MS=[8,12,16,20];BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
OBS=np.array([4,11,17,34,17]);LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24, 24, 2, 2, 2, 2, 2, 2, 24, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 5, 5, 5, 5, 5, 5, 9, 9, 9, 5, 5, 5, 20, 20, 20]
PAIRS=[(i,j,d) for (i,j),d in zip(((i,j) for i in range(9) for j in range(i+1,9)),PREFIX)]
ID=np.arange(N)
def rng(seed):return np.random.Generator(np.random.MT19937(seed))
def product(ps):
 t=ID.copy()
 for x,y in ps:t[x],t[y]=t[y],t[x]
 return t
def key(m,kind,seed,c=.015673386):
 r=rng(seed);read=np.arange(0,60,2) if kind=='uniform' else np.arange(A)
 F=np.arange(41);G=np.arange(41,83)
 S=(ID+1)%N if kind=='uniform' else np.concatenate([r.permutation(F),r.permutation(G)])
 if kind=='tc':
  xf=r.permutation(F);xg=r.permutation(G)
  for x,y in zip(xf,xg):
   if r.random()<c:S[x],S[y]=S[y],S[x]
 actions=[];trans=[];rejects=[]
 for a in range(A):
  tries=0
  while True:
   tries+=1;ps=[]
   for _ in range(m):
    x=int(r.integers(N))
    if kind=='uniform':
     y=int(r.integers(N-1));y+=y>=x
    else:
     pool=(G if x<41 else F) if r.random()<c else (F if x<41 else G)
     pool=pool[pool!=x];y=int(pool[r.integers(len(pool))])
    ps.append((x,y))
   T=product(ps);U=S[T]
   if np.all(U[read]!=read[a]):break
   assert tries<10000
  actions.append(U);trans.append(ps);rejects.append(tries)
 U=np.array(actions);M=np.zeros((N,N))
 for u in U:M[ID,u]+=1/A
 return dict(m=m,kind=kind,c=c if kind=='tc' else None,seed=seed,read=read,S=S,U=U,M=M,trans=trans,rejects=rejects)
def delta(k,a=0,b=1):return np.argsort(k['U'][a])[k['U'][b]]
def Hdelta(d):
 H=np.zeros((N,N));H[d,ID]=1.;return H
def step(H,k,different):
 U=k['U'];shared=H[U[:,:,None],U[:,None,:]].mean(axis=0)
 if not different:return shared
 return (A*(k['M']@H@k['M'].T)-shared)/(A-1)
def reward(H,k,different):
 rs=k['read'];v=H[rs,rs].mean()
 return (H[np.ix_(rs,rs)].sum()-A*v)/(A*(A-1)) if different else v
def curve(k,edits=(),H=None,T=64):
 H=Hdelta(delta(k)) if H is None else H.copy();out=[]
 for t in range(1,T+1):
  diff=t in edits;out.append(reward(H,k,diff));H=step(H,k,diff)
 return np.array(out)
def binmean(curve):return np.array([curve[a-1:b].mean() for a,b in BINS])
def summary(y,expected):
 y=np.asarray(y,float);mu=y.mean(axis=0);se=y.std(axis=0,ddof=1)/len(y)**.5
 z=np.divide(mu-expected,se,out=np.zeros_like(mu),where=se>0)
 assert np.all((se>0)|(abs(mu-expected)<1e-12))
 return dict(n=len(y),mean=mu.tolist(),expected=np.asarray(expected).tolist(),se=se.tolist(),z=z.tolist(),pass_every_bin=bool(np.all(abs(z)<=2)),failed_bins=[i for i,x in enumerate(z) if abs(x)>2])
def random_delta(r,count,kF,kN=None):
 D=np.tile(ID,(count,1));rows=np.arange(count)[:,None]
 for pool,k in [(ID,kF)] if kN is None else [(np.arange(41),kF),(np.arange(41,83),kN)]:
  assert k!=1
  if not k:continue
  pos=r.permuted(np.tile(pool,(count,1)),axis=1)[:,:k]
  D[rows,pos]=np.roll(pos,-1,axis=1)
 return D
def sim_pair(k,edits,n,seed,initial=None):
 r=rng(seed);d=delta(k);D=r.permuted(np.tile(ID,(n,1)),axis=1);E=D[:,d] if initial is None else np.take_along_axis(D,initial,axis=1)
 rows=np.arange(n);v=np.zeros((n,64),np.uint8)
 for t in range(1,65):
  a=r.integers(A,size=n);b=a.copy()
  if t in edits:
   b=r.integers(A-1,size=n);b+=b>=a
  v[:,t-1]=D[rows,k['read'][a]]==E[rows,k['read'][b]]
  D=np.take_along_axis(D,k['U'][a],axis=1);E=np.take_along_axis(E,k['U'][b],axis=1)
 return np.column_stack([v[:,a-1:b].mean(axis=1) for a,b in BINS])
def groups(t):
 # Build the active prefix equivalence classes directly from the published matrix.
 parent=list(range(9))
 def root(i):
  while parent[i]!=i:i=parent[i]
  return i
 for i,j,d in PAIRS:
  if t<d:parent[root(j)]=root(i)
 roots=[root(i) for i in range(9)];labels={v:q for q,v in enumerate(sorted(set(roots)))}
 return [labels[x] for x in roots]
assert len(PREFIX)==36
assert [next(t for t in range(25) if groups(t)[i]!=groups(t)[j]) for i,j,d in PAIRS]==PREFIX
def events(block):return {t for d in [2,5,9,20,24] for t in range(d,d+block)}
def packet_expect(k,block):
 es=events(block);out=np.zeros(64)
 for d in sorted(set(PREFIX)):
  H=np.eye(N);p=[]
  # Before the first fork both states coincide, so H is identity exactly.
  H=step(H,k,True)
  for lag in range(1,65):
   diff=d+lag in es;p.append(reward(H,k,diff));H=step(H,k,diff)
  out+=PREFIX.count(d)*np.array(p)
 return np.array([out[a-1:b].sum() for a,b in BINS])
def sim_packets(k,block,n,seed):
 r=rng(seed);deck=np.tile(ID,(n,9,1)).astype(np.uint8);U=k['U'].astype(np.uint8);read=k['read'];es=events(block)
 out=np.zeros((n,9,89),np.uint8);rows=np.arange(n)[:,None];bodies=np.arange(9)[None,:];previous=None
 for t in range(89):
  if t in es:
   g=np.array(groups(t));p=r.permuted(np.tile(np.arange(A),(n,1)),axis=1);q=p[:,g]
  else:q=np.repeat(r.integers(A,size=n)[:,None],9,axis=1)
  c=deck[rows,bodies,read[q]];out[:,:,t]=c
  if previous is not None:assert not np.any(c==previous),'universal no-double violation'
  previous=c
  deck=np.take_along_axis(deck,U[q],axis=2)
 counts=np.zeros((n,5),int)
 for i,j,d in PAIRS:
  assert np.all(out[:,i,:d]==out[:,j,:d])
  assert np.all(out[:,i,d]!=out[:,j,d])
  for z,(a,b) in enumerate(BINS):counts[:,z]+=(out[:,i,d+a:d+b+1]==out[:,j,d+a:d+b+1]).sum(axis=1)
 return counts
