from support739 import *
import random

def clique(m):
 vals=list(range(1,1<<(2*m)));mask=(1<<m)-1
 def dot(u,v):return ((u&mask)&(v>>m)).bit_count()%2 ^ (((v&mask)&(u>>m)).bit_count()%2)
 def rec(out,can):
  if len(out)==2*m+1:return out
  for v in can:
   ans=rec(out+[v],[w for w in can if w>v and dot(v,w)])
   if ans:return ans
  return None
 return rec([],vals)

def matrices(A,m):
 N=83;P=[];n=1<<m;blocks=[];fixed=[]
 for pool in (range(A),range(A,N)):
  lo=min(pool);hi=max(pool);pairs=[(x,lo+hi-x) for x in pool if x<lo+hi-x]
  for j in range(0,len(pairs)-n+1,n):blocks.append(pairs[j:j+n])
 for v in clique(m):
  p=list(range(N));b=v&(n-1);q=v>>m
  for block in blocks:
   for x in range(n):
    for z in range(2):p[block[x][z]]=block[x^b][z^((q&x).bit_count()%2)]
  P.append(p)
 return P

def run():
 clock('stage1_structured_support_before');out=[];rng=random.Random(739046000)
 for A in (27,30):
  for m in (1,2,3):
   P=matrices(A,m);I=np.arange(83);C=(I+32)%83;Ps=np.array([list(I),*P]);back=np.argsort(Ps,axis=1);Vs=np.array([[[back[h,back[a,Ps[h,Ps[a,x]]]] for x in range(83)] for a in range(len(Ps))] for h in range(len(Ps))]);best=None
   for rep in range(12):
    cls=[0]+[(a-1)%len(P)+1 for a in range(1,A)]
    if rep:rng.shuffle(cls[1:]) # first order is intentional fixed baseline; explicit shuffle below
    if rep:
     tail=cls[1:];rng.shuffle(tail);cls=[0]+tail
    U=np.array([[C[Vs[h,a]] for a in cls] for h in cls]);z=expectation(U,A)
    if best is None or z['Omega']<best['Omega']:best={**z,'class_assignment':cls}
   out.append(dict(law='CAGE_COMMUTATOR',A=A,m=m,classes=len(P),P_generators=P,**best));print(A,m,best['Omega'],flush=True)
 save('STRUCTURED_SUPPORT.json',dict(rows=out,seed=739046000,posthoc='Structured mathematical support witnesses/diagnostics; no corpus or Eye fit, no eligibility selection. Finite-context iid expectations; every generator preserves the reader cage.',certification='Float estimates carry no exact proof unless an accompanying rational replay certifies threshold.'))
 clock('stage1_structured_support_checkpoint')
if __name__=='__main__':run()
