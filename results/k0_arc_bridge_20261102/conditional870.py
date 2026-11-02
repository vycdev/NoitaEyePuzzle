"""Exact integer counting of a TC109 frame conditional on a root-0 F arc.

No text, detector, action or Eye imports. Primitive frame law is uniform
shuffles and cross probability 15673386/10**9, the TC109 floor-bucket law.
"""
from common870 import *
import random,pickle,bisect
from functools import lru_cache
from fractions import Fraction
Q=15673386;BASE=10**9
def C(n,k):return math.comb(n,k) if 0<=k<=n else 0
def fall(n,k):return math.factorial(n)//math.factorial(n-k) if 0<=k<=n else 0
def completion(a,b,c,cr,cb,cn,l,h,details=False):
 # a restricted R rows, b unrestricted F rows, c N rows; columns R/B/N.
 if min(a,b,c,cr,cb,cn,l,h)<0 or l>a+b or h>c or a+b-l+h!=cr+cb or c-h+l!=cn:return [] if details else 0
 terms=[]
 for u in range(max(0,l-b),min(a,l)+1):
  if a-u>cb:continue
  z=C(a,u)*C(b,l-u)*C(c,h)*fall(cn,l)*fall(cb,a-u)*math.factorial(cr+cb-a+u)*math.factorial(c-h)
  if z:terms.append((u,z))
 return terms if details else sum(z for _,z in terms)
def choose_weighted(rng,terms):
 total=sum(w for _,w in terms);assert total>0
 v=rng.randrange(total)
 for state,w in terms:
  if v<w:return state
  v-=w
 raise AssertionError('integer choice')
class Conditional:
 def __init__(self,N=83,A=27,H=14,Qnum=Q):
  self.N=N;self.F=N//2;self.NN=N-self.F;self.A=A;self.B=self.F-A;self.H=H;self.q=Qnum
  assert 1<=H<=self.F and 0<=A<=self.F
  self.lcm=math.lcm(*(C(self.NN,k) for k in range(self.F+1)))
  self.terms=[];self.totals=Counter();f=self.F;n=self.NN
  powq=[Qnum**k*(BASE-Qnum)**(f-k)*(self.lcm//C(n,k)) for k in range(f+1)]
  for root,size in [(0,A),(1,self.B),(2,n)]:
   if not size:continue
   initialR=int(root==0);initialB=int(root==1);initialN=int(root==2)
   for rv in range(initialR,min(A,H)+1):
    bv=H-rv
    if bv<initialB or bv>self.B:continue
    fwords=C(H-1 if root!=2 else H,rv-initialR)
    flabels=fall(A-initialR,rv-initialR)*fall(self.B-initialB,bv-initialB)
    if not flabels:continue
    for nv in range(initialN,n+1):
     nlabels=fall(n-initialN,nv-initialN)
     for x in range(H):
      shapes=(1 if nv==0 and x==0 else C(H-1,x)*C(nv-1,x-1)) if root!=2 else C(H-1,x)*C(nv-1,x)
      if not shapes:continue
      hforced=x+initialN
      mult=fwords*flabels*nlabels*shapes
      # Remaining rows/columns after the distinct prefix path is fixed.
      a=A-rv;b=f-H+1-a;c=n-nv
      cr=A-rv+initialR;cb=self.B-bv+initialB;cn=n-nv+initialN
      for k in range(max(x,hforced),f+1):
       ways=completion(a,b,c,cr,cb,cn,k-x,k-hforced)
       if ways:
        weight=size*mult*ways*powq[k]
        state=(root,rv,nv,x,k)
        self.terms.append((state,weight));self.totals[root]+=weight
  self.mass=sum(w for _,w in self.terms)
  self.denominator=N*BASE**f*math.factorial(f)*math.factorial(n)*self.lcm
  self.prob=Fraction(self.mass,self.denominator)
  self.cumulative=[];total=0
  for state,w in self.terms:total+=w;self.cumulative.append(total)
 def draw(self,rng):
  if not hasattr(self,'cumulative'):
   self.cumulative=[];total=0
   for state,w in self.terms:total+=w;self.cumulative.append(total)
  root,rv,nv,x,k=self.terms[bisect.bisect_right(self.cumulative,rng.randrange(self.mass))][0];f=self.F;n=self.NN;H=self.H
  # Labels: uniform partition R,F\R,N conditional on root type.
  allv=list(range(1,self.N));rng.shuffle(allv);pools=[[],[],[]];sizes=[self.A,self.B,n]
  pools[root]=[0];sizes[root]-=1;at=0
  for j,count in enumerate(sizes):pools[j]+=allv[at:at+count];at+=count
  R,B,NN=map(set,pools);F=R|B
  # Choose an F/N word: x nonempty internal N runs, plus initial N run if root N.
  gaps=sorted(rng.sample(range(1,H),x));blocks=x+int(root==2)
  if blocks:
   cuts=sorted(rng.sample(range(1,nv),blocks-1));lens=[b-a for a,b in zip([0]+cuts,cuts+[nv])]
  else:lens=[]
  shape=[];li=0
  if root==2:shape += [2]*lens[li];li+=1
  for j in range(H):
   shape.append(3)
   if j+1 in gaps:shape += [2]*lens[li];li+=1
  fslots=[i for i,t in enumerate(shape) if t==3]
  fixedslot=0 if root!=2 else None
  choices=fslots[1:] if root!=2 else fslots
  rslots=set(rng.sample(choices,rv-int(root==0)))
  if root==0:rslots.add(fslots[0])
  for i in fslots:shape[i]=0 if i in rslots else 1
  assert shape[0]==root
  available=[list(R-{0}),list(B-{0}),list(NN-{0})]
  for p in available:rng.shuffle(p)
  path=[0]
  for typ in shape[1:]:path.append(available[typ].pop())
  S=[None]*self.N
  for a,b in zip(path,path[1:]):S[a]=b
  W=set(path)&F;remaining_rows=set(range(self.N))-set(path[:-1]);remaining_cols=set(range(self.N))-set(path[1:])
  ar=list((R-W)&remaining_rows);br=list((F-set(ar))&remaining_rows);nr=list(NN&remaining_rows)
  rc=list(R&remaining_cols);bc=list(B&remaining_cols);nc=list(NN&remaining_cols)
  l=k-x;h=k-x-int(root==2)
  u=choose_weighted(rng,completion(len(ar),len(br),len(nr),len(rc),len(bc),len(nc),l,h,True))
  for p in [ar,br,nr,rc,bc,nc]:rng.shuffle(p)
  crossF=ar[:u]+br[:l-u];stayR=ar[u:];crossN=nr[:h];stayN=nr[h:]
  def assign(rows,cols):
   assert len(rows)==len(cols);rng.shuffle(cols)
   for a,b in zip(rows,cols):S[a]=b
  assign(crossF,nc[:l]);assign(stayR,bc[:len(stayR)])
  assign(br[l-u:]+crossN,rc+bc[len(stayR):]);assign(stayN,nc[l:])
  assert None not in S and len(set(S))==self.N
  assert sum(S[p] not in F for p in F)==k
  read=list(R);rng.shuffle(read)
  return dict(S=S,read=read,regionF=sorted(F),regionN=sorted(NN),WF=[p for p in path if p in F],path=path,root_type=root,state=[root,rv,nv,x,k])
def condition(z,H):
 S=z['S'];F=set(z['regionF']);R=set(z['read']);path=[];p=0;nf=0
 while p not in path:
  path.append(p);nf+=p in F
  if nf==H:break
  p=S[p]
 if nf!=H:return False
 W=set(path)&F;return {p for p in R if S[p] in R}<=W
def rejection_frame(N,A,rng,q=Q):
 v=list(range(N));rng.shuffle(v);F=v[:N//2];NN=v[N//2:];R=rng.sample(F,A)
 sf=F[:];sn=NN[:];rng.shuffle(sf);rng.shuffle(sn);S=[None]*N
 for p,t in zip(F,sf):S[p]=t
 for p,t in zip(NN,sn):S[p]=t
 xf=F[:];xn=NN[:];rng.shuffle(xf);rng.shuffle(xn)
 for p,t in zip(xf,xn):
  if rng.randrange(BASE)<q:S[p],S[t]=S[t],S[p]
 return dict(S=S,regionF=F,regionN=NN,read=R)
def setup():
 checkpoint('law_count_before');out={}
 for A in [27,30]:
  tic=time.monotonic();c=Conditional(A=A)
  with (G/f'conditional_{A}.pickle').open('wb') as f:pickle.dump(c.__dict__,f)
  p=float(c.prob);out[str(A)]=dict(probability=p,bits=-math.log2(p),exact_numerator=str(c.prob.numerator),exact_denominator=str(c.prob.denominator),states=len(c.terms),seconds=time.monotonic()-tic,root_masses={str(k):v/c.mass for k,v in c.totals.items()})
  rng=random.Random(870002000+A)
  for i in range(128):assert condition(c.draw(rng),14)
  print('COUNT',A,out[str(A)]['bits'],out[str(A)]['seconds'],flush=True)
 write(D/'FRAME_PRICE.json',dict(law='uniform primitive TC109 frame with floor-bucket crossing probability; root-0 cycle prefix through its 14th F site; no cycle restart',by_alphabet=out,exact=True,seeded_qualification='Integer combinatorial prior; not enumeration of the deterministic 32-bit TC109 seed image.'))
 checkpoint('law_count_complete')
if __name__=='__main__':setup()
