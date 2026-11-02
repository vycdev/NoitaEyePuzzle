"""Literal state mechanisms. No source/solver/gate inputs or hidden key fields."""
from m61_common import *
from itertools import combinations,permutations,product
from m61_legacy_propose import MODELS
UNITS=[x for x in range(1,27) if math.gcd(x,27)==1]

def partitions(n):
 out=[]
 def grow(s):
  if len(s)==n:out.append(tuple(s));return
  for a in range(max(s)+2):grow(s+[a])
 grow([0]);return out

def canon_partition(p):
 d={};return tuple(d.setdefault(v,len(d)) for v in p)

STATES={
 'N1':list(product(range(2),repeat=4)),
 'N2':[tuple(int(i in c) for i in range(9)) for c in combinations(range(9),4)],
 'N3':list(product(range(4),repeat=3)),
 'N4':list(product(range(2),repeat=7)),
 'N5':list(permutations(range(6))),
 'N6':partitions(5),
 'N7':list(product(range(5),repeat=2)),
 'E1':list(range(27)),'E2':list(product(range(27),repeat=2)),
 'E3':list(range(27)),
 'E4':list(product(UNITS,range(27),range(27))),
 'E5':list(product(range(27),range(3)))}
STATES['N2'].sort()
INDEX={m:{s:i for i,s in enumerate(v)} for m,v in STATES.items()}

def shift_count(m):return 1 if m=='E4' else 27

def step(m,state,b):
 """Return (nonzero additive step, new state); b is shifted source except E4."""
 if m=='N1':
  h=sum(v*2**i for i,v in enumerate(state));x=list(state);x[b%4]+=1+b//4
  while max(x)>=2:
   j=next(i for i,v in enumerate(x) if v>=2);x[j]-=2
   if j:x[j-1]+=1
   if j<3:x[j+1]+=1
  new=tuple(x)
 elif m=='N2':
  h=sum((i+1)*v for i,v in enumerate(state));x=list(state)
  for i in range(9):
   if state[i] and not state[(i+1)%9]:x[i]=0;x[(i+1)%9]=1
  i=b%9;j=3+b//9;x[i],x[j]=x[j],x[i];new=tuple(x)
 elif m=='N3':
  h=sum(v*4**i for i,v in enumerate(state));new=tuple(3 if v==(b//3**i)%3 else (b//3**i)%3 for i,v in enumerate(state))
 elif m=='N4':
  h=sum(v*2**i for i,v in enumerate(state))%82;x=list(state);i=1+b%7
  x[:i]=[1-v for v in x[:i][::-1]];r=1+b//7;new=tuple(x[r:]+x[:r])
 elif m=='N5':
  h=sum((i+1)*v for i,v in enumerate(state))%82;x=list(state)
  for j in range(3):
   z=x.index(0);neighbors=sorted(i for i in range(6) if abs(i//3-z//3)+abs(i%3-z%3)==1)
   q=neighbors[(b//3**j)%3%len(neighbors)];x[z],x[q]=x[q],x[z]
  new=tuple(x)
 elif m=='N6':
  h=INDEX[m][state];x=list(state);i=b%5;j=(i+1+b//5)%5
  if x[i]!=x[j]:
   old=x[j];x=[x[i] if v==old else v for v in x]
  else:x[i]=5
  rot=b//5;z=[0]*5
  for v in range(5):z[(v+rot)%5]=x[v]
  new=canon_partition(z)
 elif m=='N7':
  x,y=state;h=5*x+y;x=min(4,x+b%3);y=min(4,y+b//3%3)
  if x+y>=5:q=min(x,y);x-=q;y-=q
  if b//9==1:x=max(0,x-1)
  if b//9==2:y=max(0,y-1)
  new=(x,y)
 elif m=='E1':h=state;new=b
 elif m=='E2':r,s=state;h=(r+27*s)%82;new=(b,r)
 elif m=='E3':h=7*(state//3)+state%3;new=b
 elif m=='E4':
  u,v,r=state;t=u*b+v+r
  return 1+(3*(t%27)+r)%82,(u,v,t//27)
 elif m=='E5':r,j=state;h=r+27*j;new=(b,(j+1)%3 if b==r else 0)
 else:raise ValueError(m)
 d=1+(3*b+h)%82
 if m=='E2':d=pow(d,-1,83)
 return d,new

def draw_key(m,rng):
 if m=='C3':return [rng.choice(UNITS),rng.randrange(27),rng.randrange(3),rng.randrange(3),rng.randrange(1,83),rng.randrange(83)]
 return [rng.randrange(len(STATES[m])),rng.randrange(shift_count(m)),rng.randrange(1,83),rng.randrange(83)]

def c3_transition(key,state,a):
 u,v=key[:2];order=sorted(range(27),key=lambda j:(state[j],j));b=(u*a+v)%27;k=order.index(b)
 q=3*k+state[b];z=sum(j*state[j] for j in range(27));r=(q+z)%82
 new=list(state);new[b]=(new[b]+1)%3;new[(b+1)%27]=(new[(b+1)%27]-1)%3
 return r,new

def encode(m,key,pt):
 out=[]
 for body in pt:
  p=82;ys=[]
  if m=='C3':state=[(key[2]*j+key[3])%3 for j in range(27)]
  else:state=STATES[m][key[0]]
  for a in body:
   if m=='C3':r,state=c3_transition(key,state,a);p=r+int(r>=p)
   else:d,state=step(m,state,(a+key[1])%27);p=(p+d)%83
   ys.append((key[-2]*p+key[-1])%83)
  out.append(ys)
 return out

def inverse(m,key,ct):
 """Literal27-next-source-symbol physical inverse, not algebra/table lookup."""
 out=[];mi=pow(key[-2],-1,83)
 for body in ct:
  p=82;xs=[]
  if m=='C3':state=[(key[2]*j+key[3])%3 for j in range(27)]
  else:state=STATES[m][key[0]]
  for y in body:
   target=(y-key[-1])*mi%83;found=[]
   for a in range(27):
    if m=='C3':r,new=c3_transition(key,state,a);z=r+int(r>=p)
    else:d,new=step(m,state,(a+key[1])%27);z=(p+d)%83
    if z==target:found.append((a,new))
   if len(found)!=1:return None
   a,state=found[0];xs.append(a);p=target
  out.append(xs)
 return out

_TABLES={}
def tables(m):
 """Public finite state tables for fast census; all initial states remain keyed."""
 import numpy as np
 if m in _TABLES:return _TABLES[m]
 n=len(STATES[m]);em=np.zeros((n,27),np.int16);nx=np.zeros((n,27),np.int32);iv=np.full((n,83),-1,np.int16)
 for s,state in enumerate(STATES[m]):
  for b in range(27):
   d,new=step(m,state,b);em[s,b]=d;nx[s,b]=INDEX[m][new];assert iv[s,d]==-1;iv[s,d]=b
 _TABLES[m]=(em,nx,iv);return _TABLES[m]
