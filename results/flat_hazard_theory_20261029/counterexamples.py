"""Construct legal single-fork flat-return witnesses inside both action supports."""
from model import *
from validate import clock,save
import json
from pathlib import Path
O=Path(__file__).resolve().parent

def cycle(p,sites):
 for x,y in zip(sites,sites[1:]+sites[:1]):p[x]=y

def build(m,kind,large=False):
 r=rng(122100000+m+(100 if kind=='tc' else 0)+(1000 if large else 0));d=ID.copy();U=ID.copy()
 if large:
  assert kind=='uniform' and m==20
  ps=[(i,i+1) for i in range(0,72,2)]+[(72,73),(73,74),(75,76),(76,77)]
  d=product(ps)
  for i in range(36):
   U[2*i]=2*((i+1)%36)+(1 if i==35 else 0)
   U[2*i+1]=2*((i+1)%36)+(0 if i==35 else 1)
  for x,y in zip([72,75,73,76,74,77],[75,73,76,74,77,72]):U[x]=y
  cycle(U,list(range(78,83)));merges=[(0,72),(0,78)];f=78
  pa=list(reversed(ps[:20]));pb=ps[20:]
 else:
  d=product([(0,1),(1,2)]);cycle(U,[0,1,2])
  if kind=='uniform':
   cycle(U,list(range(3,42)));cycle(U,list(range(42,83)));merges=[(0,3),(0,42)];f=10
  else:
   cycle(U,list(range(3,22)));cycle(U,list(range(22,41)));cycle(U,list(range(41,83)));merges=[(0,3),(0,22)];f=10
  pa=[];pb=[(0,1),(1,2)]
 S=U[product(merges)];pc=list(reversed(merges))
 assert np.array_equal(S[product(pc)],U)
 assert np.array_equal(d[U],U[d]),'commutation'
 def pad(ps):
  ps=list(ps)
  assert (m-len(ps))%2==0 and len(ps)<=m
  return ps+[(4,5)]*(m-len(ps))
 pa=pad(pa);pb=pad(pb);pc=pad(pc)
 ua=S[product(pa)];ub=S[product(pb)]
 assert np.array_equal(np.argsort(ua)[ub],d)
 pool=ID if kind=='uniform' else np.arange(41)
 for tries in range(10000):
  X=[0,f];blocked={2,int(np.argsort(U)[f])}
  for x in r.permutation(pool):
   x=int(x)
   if x in X or x in blocked:continue
   if kind=='uniform' and (S[x] in X or np.argsort(S)[x] in X):continue
   X.append(x)
   if len(X)==A:break
  if len(X)!=A:continue
  if kind=='uniform' and set(S[X])&set(X):continue
  ca=[x for x in X if x not in (0,f) and x not in ua[X]]
  cb=[x for x in X if x not in (0,f) and x not in ub[X]]
  pairs=[(x,y) for x in ca for y in cb if x!=y]
  if not pairs:continue
  x,y=pairs[0];read=np.array([x,y,0,f]+[p for p in X if p not in [x,y,0,f]])
  assert len(read)==A;break
 else:raise AssertionError('constructible reader bank not found')
 actions=[];trans=[]
 for a in range(A):
  if a==0:p=pa
  elif a==1:p=pb
  elif a in (2,3):p=pc
  else:
   for _ in range(10000):
    p=[]
    for j in range(m):
     x=int(r.integers(N));pool2=(np.arange(41) if x<41 else np.arange(41,83)) if kind=='tc' else ID
     pool2=pool2[pool2!=x];y=int(r.choice(pool2));p.append((x,y))
    if np.all(S[product(p)][read]!=read[a]):break
   else:raise AssertionError('unused letter legality')
  act=S[product(p)];assert len(p)==m and np.all(act[read]!=read[a]);actions.append(act);trans.append(p)
 actions=np.array(actions)
 if kind=='uniform':
  seen=[];q=0
  while q not in seen:seen.append(q);q=int(S[q])
  assert len(seen)==83 and not (set(S[read])&set(read))
 else:
  assert np.all(S[:41]<41) and np.all(S[41:]>=41) and np.all(read<41)
  assert all((x<41)==(y<41) for ps0 in trans for x,y in ps0)
 return {'m':m,'kind':kind,'U':actions,'S':S,'read':read,'trans':trans,'delta':d,'construction_tries':tries+1}

def sim(k,n,seed):
 r=rng(seed);rows=np.arange(n);D=np.tile(k['U'][0],(n,1));E=np.tile(k['U'][1],(n,1));v=np.zeros((n,64),np.uint8)
 for t in range(64):
  q=np.where(r.random(n)<1/16,3,2)
  v[:,t]=D[rows,k['read'][q]]==E[rows,k['read'][q]]
  # The emitted return bit equals the fixed-reader choice pathwise.
  assert np.array_equal(v[:,t],q==3)
  D=np.take_along_axis(D,k['U'][q],axis=1);E=np.take_along_axis(E,k['U'][q],axis=1)
 return np.column_stack([v[:,a-1:b].mean(axis=1) for a,b in BINS])

def main():
 clock('before_single_fork_counterexamples');out=[];keys={}
 for kind in ['uniform','tc']:
  for m in MS:
   k=build(m,kind);name=f'{kind}-m{m}-k3';y=sim(k,4000,122110000+len(out));out.append({'cell':name,'k':3,'further_edits':0,'p_exact':1/16,'construction_tries':k['construction_tries'],**summary(y,np.repeat(1/16,5))});keys[name]=k
 k=build(20,'uniform',True);y=sim(k,4000,122110000+len(out));name='uniform-m20-k78';out.append({'cell':name,'k':78,'further_edits':0,'p_exact':1/16,**summary(y,np.repeat(1/16,5))});keys[name]=k
 save('COUNTEREXAMPLES.json',{'cells':out,'pairs_per_cell':4000,'pairs_total':4000*len(out),'strict_failures':[x['cell'] for x in out if not x['pass_every_bin']],'scope':'Legal support witnesses, not typical random keys or natural-text explanations. TC zero-crossing keys have positive probability at frozen positive c. Single fork at0; thereafter only letters2/3 with probabilities15/16 and1/16.'})
 save('COUNTEREXAMPLE_KEYS.json',{name:{s:(v.tolist() if isinstance(v,np.ndarray) else v) for s,v in k.items()} for name,k in keys.items()})
 clock('single_fork_counterexamples_complete')
if __name__=='__main__':main()
