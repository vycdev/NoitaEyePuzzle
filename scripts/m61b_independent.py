"""Independent scalar M61 action construction; imports no model/search code."""
from m61b_common import *
import itertools
import numpy as np
P=list(itertools.permutations(range(3)))
C=[(a,b) for a in range(6) for b in range(a+1,6) if b-a not in (1,5)]
def crosses(e,f):
 a,b=e;c,d=f;return a<c<b<d or c<a<d<b
TR=[tuple(x) for x in itertools.combinations(C,3) if all(not crosses(e,f) for e,f in itertools.combinations(x,2))]
E=list(itertools.combinations(range(4),2))
def route(edges,start,end):
 q=[(start,[])];seen=set()
 while q:
  v,p=q.pop(0)
  if v==end:return p
  if v in seen:continue
  seen.add(v)
  for e in edges:
   if v in e:q.append((e[0]+e[1]-v,p+[e]))
 return None
TT=[tuple(x) for x in itertools.combinations(E,3) if all(route(x,0,j) is not None for j in (1,2,3))]
SIZE={'A1':15,'A2':4592,'A3':83,'A4':27,'N1':216,'N2':14,'N3':64,'N4':16,'N5':16,'N6':36}
def permute(p,q):return tuple(p[v] for v in q)
def rotate(x,n):return sum(((x>>i)&1)<<((i+n)%3) for i in range(3))
def step(m,r,b):
 ranks=tuple(2*i for i in range(27));other=tuple(i for i in range(83) if i not in ranks)
 if b==0:return [(i+1)%83 for i in range(83)],r if m[0]=='A' else 0
 nr=r
 if m=='A1':
  z=(r+b)%15;slope=-1 if b&1 else 1;shift=53+2*z if b&1 else 1+2*z
  return [(shift+slope*j)%83 for j in range(83)],nr
 if m=='A2':
  q,t=divmod(r,56);slope=1+b*q%82
  allowed=[v for v in range(83) if all((slope*a+v)%83!=2*b for a in ranks)]
  return [(slope*j+allowed[(b+t)%56])%83 for j in range(83)],nr
 if m=='A3':
  a=[pow((j+b+r)%83,81,83) for j in range(83)];loc=a.index(2*b)
  if loc in ranks:
   dest=next(j for j in other if a[j]!=2*b);a[loc],a[dest]=a[dest],a[loc]
  return a,nr
 if m in ('A4','N2','N3','N5','N6'):H=r
 if m=='N1':
  beads=[P[r//6**j%6] for j in range(3)];H=r;i=b%2
  for _ in range(1+b//2%3):
   x,y=beads[i:i+2];yi=tuple(y.index(j) for j in range(3));beads[i:i+2]=[y,permute(yi,permute(x,y))]
  t=b//6%3;beads=beads[t:]+beads[:t];nr=sum(P.index(p)*6**j for j,p in enumerate(beads))
 elif m=='N2':
  edges=set(TR[r]);boundary={tuple(sorted((j,(j+1)%6))) for j in range(6)}
  for _ in range(1+b//3%3):
   e=sorted(edges)[b%3];tips=[v for v in range(6) if v not in e and all(tuple(sorted((w,v))) in edges|boundary for w in e)]
   edges.remove(e);edges.add(tuple(sorted(tips)))
  nr=TR.index(tuple(sorted(edges)))
 elif m=='N3':
  x,y=r%8,r//8;nr=y+8*(x^rotate(y,1)^(y&rotate(y,2))^(b%8))
 elif m=='N4':
  s,x=divmod(r,8);H=x+8*s;u=b%8
  x0,x1,x2=((x>>j)&1 for j in range(3));u0,u1,u2=((u>>j)&1 for j in range(3))
  ss=s^((x0*u1+x1*u2+x2*u0+x0*x1*u2+x0*u1*u2)&1);nr=ss*8+(x^u)
 elif m=='N5':
  edges=set(TT[r]);e=E[b%6]
  if e not in edges:
   cyc=route(edges,*e);remove=sorted(cyc,key=lambda v:((v[0]+4*v[1]+b//6)%7,v))[-1];edges.remove(remove);edges.add(e)
  nr=TT.index(tuple(sorted(edges)))
 elif m=='N6':
  x,y=1+r%6,1+r//6
  for _ in range(1+b%3):x,y=y,((1+y)%7 or 1)*pow(x,5,7)%7
  if b//3%2:x,y=y,x
  nr=x-1+6*(y-1)
 out=list(range(83))
 for bank in (ranks,other):
  n=len(bank);z=((b if bank is ranks else 3*b)+H)%n if m=='A4' else (b+H)%n
  order=[(j+z)%n for j in range(n)]
  if m!='A4':
   ell=2+(b//3+H)%(n-1);order=list(reversed(order[:ell]))+order[ell:]
  for i,j in enumerate(order):out[bank[i]]=bank[j]
 return [out[(i+1)%83] for i in range(83)],nr
def build():
 checkpoint('independent_action_controls_before');start=time.monotonic();rows=[]
 for m,ns in SIZE.items():
  A=np.empty((ns,27,83),np.uint8);Ai=np.empty_like(A);nx=np.empty((ns,27),np.int32)
  for r in range(ns):
   for b in range(27):
    a,nr=step(m,r,b);A[r,b]=a;Ai[r,b]=np.argsort(a);nx[r,b]=nr
  for name,v in [('A',A),('Ai',Ai),('nx',nx)]:
   assert np.array_equal(v,np.load(G/'tables'/f'{m}_{name}.npy')),(m,name)
   np.save(G/'tables'/f'INDEPENDENT_{m}_{name}.npy',v)
  rows.append(dict(model=m,action_cells=ns*27*83,transition_cells=ns*27,all_equal=True));print('independent tables',m,flush=True)
 write(R/'INDEPENDENT_ACTION_CONTROLS.json',dict(label='PASS',rows=rows,no_model_or_search_imports=True));charge('independent_actions_build_controls',time.monotonic()-start);checkpoint('independent_action_controls_complete')
if __name__=='__main__':build()
