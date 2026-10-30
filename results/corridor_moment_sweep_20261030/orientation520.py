"""Physical-path orientation mutant: composition in the wrong order must differ."""
from sweep520 import *
from fractions import Fraction as F
from collections import defaultdict
clock('supplementary_orientation_start')
n=7;A=3;U=[[(i+s)%n for i in range(n)] for s in (1,2,6)];U[1][0],U[1][3]=U[1][3],U[1][0]
k=dict(N=n,A=A,read=[0,2,4],actions=U);p=[F(1,6),F(1,3),F(1,2)];hist=[0]*9;hist[1]=1;hist[3]=2;hist[8]=1
def enumerate_decks(reverse):
 out=[F(0)]*4
 for K,weight in [(1,F(1,4)),(3,F(1,2)),(8,F(1,4))]:
  d={(tuple(range(n)),tuple(range(n))):weight}
  for t in range(5):
   pairs=[(a,b,p[a]*p[b]/(1-sum(v*v for v in p))) for a in range(A) for b in range(A) if a!=b] if t<K else [(a,a,p[a]) for a in range(A)]
   if t:out[t-1]+=sum((w*q for (x,y),w in d.items() for a,b,q in pairs if x[k['read'][a]]==y[k['read'][b]]),F(0))
   if t<4:
    new=defaultdict(F)
    for (x,y),w in d.items():
     for a,b,q in pairs:
      if reverse:xx=tuple(U[a][v] for v in x);yy=tuple(U[b][v] for v in y)
      else:xx=tuple(x[v] for v in U[a]);yy=tuple(y[v] for v in U[b])
      new[(xx,yy)]+=w*q
    d=new
 return out
forward=enumerate_decks(False);wrong=enumerate_decks(True);v=curve(k,np.array([float(a) for a in p]),hist,T=4)
error=max(abs(float(a)-b) for a,b in zip(forward,v));separation=max(abs(float(a-b)) for a,b in zip(forward,wrong));assert error<1e-12 and separation>1e-4
save(D/'ORIENTATION.json',dict(N=n,A=A,horizon=4,forward=list(map(str,forward)),wrong_composition=list(map(str,wrong)),forward_float_max_error=error,mutant_separation=separation,law='K=1,3,8 weights 1/4,1/2,1/4, nonuniform 1/6,1/3,1/2'))
clock('supplementary_orientation_checkpoint')
