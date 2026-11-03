"""Ten literal bounded-key machines. No source, target, or gate access."""
from m64_pin_common import *
from itertools import permutations,combinations,product
RANKS=list(range(0,54,2));COMP=[x for x in range(83) if x not in RANKS]
PERMS=list(permutations(range(3)))
def comp(p,q):return tuple(p[q[i]] for i in range(len(p)))
def pinv(p):return tuple(p.index(i) for i in range(len(p)))
def crossed(a,b):
 x,y=a;u,v=b
 return (x<u<y<v) or (u<x<v<y)
CHORDS=[(a,b) for a in range(6) for b in range(a+1,6) if b-a not in [1,5]]
TRI=[tuple(c) for c in combinations(CHORDS,3) if not any(crossed(a,b) for a,b in combinations(c,2))]
EDGES=list(combinations(range(4),2))
def path_edges(tree,a,b):
 stack=[(a,[])];seen=set()
 while stack:
  v,path=stack.pop()
  if v==b:return path
  if v in seen:continue
  seen.add(v)
  for e in tree:
   if v in e:stack.append((e[0] if e[1]==v else e[1],path+[e]))
 return None
TREES=[tuple(e) for e in combinations(EDGES,3) if all(path_edges(e,0,b) is not None for b in range(1,4))]
assert len(TRI)==14 and len(TREES)==16
SIZES={'A1':15,'A2':82*56,'A3':83,'A4':27,'N1':216,'N2':14,'N3':64,'N4':16,'N5':16,'N6':36}
def initial(m,r):
 if m=='N1':return tuple(PERMS[(r//6**j)%6] for j in range(3))
 if m=='N2':return TRI[r]
 if m=='N3':return (r%8,r//8)
 if m=='N4':return (r//8,r%8)
 if m=='N5':return TREES[r]
 if m=='N6':return (1+r%6,1+r//6)
 return None
def rol3(x,n):return ((x<<n)|(x>>(3-n)))&7
def sign(x,u):
 x0,x1,x2=[(x>>j)&1 for j in range(3)];u0,u1,u2=[(u>>j)&1 for j in range(3)]
 return (x0*u1+x1*u2+x2*u0+x0*x1*u2+x0*u1*u2)%2
def loopmul(a,b):
 s,x=a;t,u=b
 return (s^t^sign(x,u),x^u)
def state_step(m,state,b):
 if m=='N1':
  z=list(state);H=sum(PERMS.index(v)*6**j for j,v in enumerate(z));i=b%2
  for _ in range(1+(b//2)%3):
   x,y=z[i:i+2];z[i:i+2]=[y,comp(comp(pinv(y),x),y)]
  t=(b//6)%3;return H,tuple(z[t:]+z[:t])
 if m=='N2':
  H=TRI.index(state);z=set(state)
  boundary={tuple(sorted((i,(i+1)%6))) for i in range(6)}
  for _ in range(1+(b//3)%3):
   edge=sorted(z)[b%3];a,c=edge
   tips=[v for v in range(6) if v not in edge and tuple(sorted((a,v))) in z|boundary and tuple(sorted((c,v))) in z|boundary]
   assert len(tips)==2
   z.remove(edge);z.add(tuple(sorted(tips)))
  new=tuple(sorted(z));assert new in TRI;return H,new
 if m=='N3':
  x,y=state;return x+8*y,(y,x^rol3(y,1)^(y&rol3(y,2))^(b%8))
 if m=='N4':
  s,x=state;return x+8*s,loopmul(state,(0,b%8))
 if m=='N5':
  H=TREES.index(state);edge=EDGES[b%6];z=set(state)
  if edge not in z:
   route=path_edges(z,*edge);drop=max(route,key=lambda e:((e[0]+4*e[1]+b//6)%7,e));z.remove(drop);z.add(edge)
  new=tuple(sorted(z));assert new in TREES;return H,new
 if m=='N6':
  x,y=state;H=x-1+6*(y-1)
  for _ in range(1+b%3):x,y=y,((1+y) if y!=6 else 1)*pow(x,-1,7)%7
  if (b//3)%2:x,y=y,x
  assert x and y;return H,(x,y)
 raise ValueError(m)
def action(m,r,state,b):
 if b==0:return [(i+1)%83 for i in range(83)],initial(m,0)
 if m=='A1':
  slope=1 if b%2==0 else -1;v=(2*((b+r)%15)+1) if slope==1 else (53+2*((b+r)%15))
  return [(slope*i+v)%83 for i in range(83)],None
 if m=='A2':
  q,t=divmod(r,56);u=1+(b*q)%82;forbidden={(RANKS[b]-u*x)%83 for x in RANKS};legal=[v for v in range(83) if v not in forbidden];v=legal[(b+t)%56]
  return [(u*i+v)%83 for i in range(83)],None
 if m=='A3':
  U=[pow((i+b+r)%83,-1,83) if (i+b+r)%83 else 0 for i in range(83)];at=U.index(RANKS[b])
  if at in RANKS:
   q=next(i for i in COMP if U[i]!=RANKS[b]);U[at],U[q]=U[q],U[at]
  return U,None
 if m=='A4':H=r;new=None
 else:H,new=state_step(m,state,b)
 P=list(range(83))
 for K in [RANKS,COMP]:
  n=len(K)
  if m=='A4':
   z=(b+H)%n if K is RANKS else (3*b+H)%n;order=list(range(n));order=order[z:]+order[:z]
  else:
   z=(b+H)%n;order=list(range(n));order=order[z:]+order[:z];ell=2+(b//3+H)%(n-1);order[:ell]=order[:ell][::-1]
  for i,j in enumerate(order):P[K[i]]=K[j]
 return [P[(i+1)%83] for i in range(83)],new
def draw_key(m,rng):return [rng.randrange(SIZES[m]),rng.randrange(27),rng.randrange(1,83),rng.randrange(83)]
def encode(m,key,pt):
 r,k,mul,off=key;out=[]
 for body in pt:
  D=[(mul*i+off)%83 for i in range(83)];state=initial(m,r);ys=[]
  for a in body:
   b=(a+k)%27;ys.append(D[RANKS[b]]);A,state=action(m,r,state,b);D=[D[v] for v in A]
  out.append(ys)
 return out
def inverse(m,key,ct):
 r,k,mul,off=key;out=[]
 for body in ct:
  D=[(mul*i+off)%83 for i in range(83)];state=initial(m,r);xs=[]
  for y in body:
   found=[b for b in range(27) if D[RANKS[b]]==y]
   if len(found)!=1:return None
   b=found[0];xs.append((b-k)%27);A,state=action(m,r,state,b);D=[D[v] for v in A]
  out.append(xs)
 return out
