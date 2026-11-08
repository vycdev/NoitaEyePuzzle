"""Fourteen new finite puzzle machines; no card-deck action or text-blind clock.

All mechanical rules are public. The only fitted key is an arbitrary S83
coordinate naming. Reset at body start,28,36,and copied-source start is a
prospective framing premise. Nonlinear body charts after49 are credited reuse.
"""
from m103_1187_common import *
B=tuple(pow(a+1,5,83) for a in range(30))
FINITE={'SOW15':15,'INTERLOCK16':16,'CABLE24':24,'AVALANCHE16':16,'RECHARGE27':27,'ECHO49':49,'SIPHON25':25,'REACTION36':36,'PHEROMONE27':27,'PAWL21':21,'QUEUE25':25,'BILLIARD32':32,'CACHE60':60,'FERMENT25':25}
DESIGNS=list(FINITE)
@lru_cache(None)
def chart(b):
 if not b:return list(range(83))
 e=next(e for e in range(2*b+1,332) if math.gcd(e,82)==1)
 return [(pow((x+3*b)%83,e,83)+b*b)%83 for x in range(83)]
def reset(b,t):return t in (0,28,36,ALIGN[b])
def perm(seed):
 p=list(range(83));random.Random(seed).shuffle(p);return p
def key_draw(name,seed):return dict(sigma=perm(seed^0x11870000))
@lru_cache(None)
def sowstates():return tuple((a,b,4-a-b) for a in range(5) for b in range(5-a))
@lru_cache(None)
def cablestates():return tuple(itertools.permutations(range(4)))
@lru_cache(None)
def cachestates():return tuple(itertools.permutations(range(5),3))
def mechanics(name,s,a):
 """Literal mechanical state update; used independently from cached tables."""
 if name=='SOW15':
  pits=list(sowstates()[s]);j=a%3;grains=pits[j];pits[j]=0
  for k in range(grains):pits[(j+k+1)%3]+=1
  return sowstates().index(tuple(pits))
 if name=='INTERLOCK16':
  j=a%4;route=(j+1)%4
  return s^(1<<j) if not(s>>route&1) else s^(1<<((j+2)%4))
 if name=='CABLE24':
  p=list(cablestates()[s]);j=a%3
  if a%2:p[j:j+2]=reversed(p[j:j+2])
  else:p=p[1:]+p[:1]
  return cablestates().index(tuple(p))
 if name=='AVALANCHE16':
  h=[s>>j&1 for j in range(4)];h[a%4]+=1
  # Directed path with dissipative sink: stabilization terminates by potential.
  for j in range(4):
   while h[j]>=2:
    h[j]-=2
    if j<3:h[j+1]+=1
  return sum(v<<j for j,v in enumerate(h))
 if name=='RECHARGE27':
  timers=[s//3**j%3 for j in range(3)];timers=[max(0,x-1) for x in timers];timers[a%3]=2
  return sum(x*3**j for j,x in enumerate(timers))
 if name=='ECHO49':
  # Two most recent emitted residues; source is not stored as a one-letter clock.
  u,v=divmod(s,7);z=(B[a]+11*u+3*v)%83
  return 7*v+z%7
 if name=='SIPHON25':
  u,v=divmod(s,5);u=(u+1+a%3)%5;flow=min(u,(a//3)%3);u-=flow;v=(v+flow)%5
  return 5*u+v
 if name=='REACTION36':
  u,v=divmod(s,6)
  if a%3==0:u=(u+1)%6
  elif a%3==1:
   if u:u-=1;v=(v+1)%6
  elif v:v-=1;u=(u+2)%6
  return 6*u+v
 if name=='PHEROMONE27':
  h=[s//3**j%3 for j in range(3)];h=[max(0,x-1) for x in h];h[a%3]=min(2,h[a%3]+1+a//3%2)
  return sum(x*3**j for j,x in enumerate(h))
 if name=='PAWL21':
  wheel,pawl=divmod(s,3);step=(1+a//3%3) if a%3!=pawl else 0
  return 3*((wheel+step)%7)+(pawl+(a%2))%3
 if name=='QUEUE25':
  u,v=divmod(s,5)
  if a%2:u=min(4,u+1)
  else:v=min(4,v+1)
  if a%3==0:
   if u>=v:u=max(0,u-1)
   else:v=max(0,v-1)
  return 5*u+v
 if name=='BILLIARD32':
  x,d=divmod(s,4);dx=(1,2,-1,-2)[d];y=x+dx*(1+a%3)
  if y<0 or y>7:d=(d+2)%4
  return 4*(y%8)+(d+(a//3)%2)%4
 if name=='CACHE60':
  p=list(cachestates()[s]);item=a%5
  if item in p:p.remove(item)
  p=[item]+p[:2]
  return cachestates().index(tuple(p))
 if name=='FERMENT25':
  sugar,enzyme=divmod(s,5);sugar=(sugar+int(a%5==0))%5;consumed=min(sugar,1+enzyme//3);sugar-=consumed;enzyme=(enzyme+consumed-int(a%4==0))%5
  return 5*sugar+enzyme
 raise KeyError(name)
def emission(name,s,a):
 if name=='ECHO49':u,v=divmod(s,7);return (B[a]+11*u+3*v)%83
 # A mechanical fingerprint selects one affine coordinate chart. No hidden
 # per-state banks or per-letter action map, no small-seed inference.
 shift=(17*s+3*s*s)%83;mult=pow(2,1+s%7,83)
 return (mult*B[a]+shift)%83
@lru_cache(None)
def table(name,A=27):
 T=[[emission(name,s,a) for a in range(A)] for s in range(FINITE[name])];N=[[mechanics(name,s,a) for a in range(A)] for s in range(FINITE[name])]
 assert all(len(set(row))==A for row in T);return T,N

def encode(name,key,pt,commuting=False):
 T,N=table(name,max(27,max(sum(pt,[]),default=0)+1));rows=[]
 for b,row in enumerate(pt):
  s=0;out=[];C=[(x+7*b)%83 for x in range(83)] if commuting else chart(b)
  for t,a in enumerate(row):
   if reset(b,t):s=0
   z=T[s][a];s=N[s][a];out.append(key['sigma'][z if t<49 else C[z]])
  rows.append(out)
 return rows

def physical(name,key,pt,commuting=False):
 # Scalar replay computes mechanics/emission, never reads the production tables.
 rows=[]
 for b,row in enumerate(pt):
  state=0;out=[]
  for t,a in enumerate(row):
   if t==0 or t==28 or t==36 or t==ALIGN[b]:state=0
   z=emission(name,state,a);state=mechanics(name,state,a)
   if t>=49:z=(z+7*b)%83 if commuting else chart(b)[z]
   out.append(key['sigma'][z])
  rows.append(out)
 return rows

defs(ROOT/'scripts/m102_1181_models.py',{'random_packet','prefix'},globals())
