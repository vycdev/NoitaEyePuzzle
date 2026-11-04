"""Space-triggered cumulative puzzle ciphers with a uniquely decodable guard.

No uniform synchronizing length is claimed. The public clock resets the register
only after a space; a plaintext without spaces can preserve a state difference.
"""
from rsync997_common import *
from functools import lru_cache
IDS=['SPACE_CLOCK_'+str(i)for i in range(8)];AA=[27,30]*4
DOMAIN=82*83*83
RATE=[1,2,3,5,7,11,13,17];MULT=[1,7,5,11,7,13,8,17]
def unpack(k):return 1+k//6889,(k//83)%83,k%83
@lru_cache(maxsize=None)
def naming(j,r):
 if j%4==0:return pow(r,3,83)
 if j%4==1:return pow(r,5,83)
 if j%4==2:return pow(r,81,83)
 return sorted(range(83),key=lambda x:int(f'{x:07b}'[::-1],2)).index(r)
def jumps(j):return[1+83*((MULT[j]*a+j)%AA[j])//AA[j]for a in range(AA[j])]
def encode(j,key,pt):
 m,q,b=unpack(key);steps=jumps(j);out=[]
 for row in pt:
  x=q;prev=None;body=[]
  for t,a in enumerate(row):
   r=(x+steps[a])%83
   if r==prev:r=(r+1)%83
   body.append((m*naming(j,r)+b)%83);prev=r;x=(q+RATE[j]*(t+1))%83 if a==AA[j]-1 else r
  out.append(body)
 return out

def decode(j,key,ct):
 m,q,b=unpack(key);inv=pow(m,-1,83);back={naming(j,r):r for r in range(83)};steps=jumps(j);lookup={r:a for a,r in enumerate(steps)};out=[]
 for row in ct:
  x=q;prev=None;body=[]
  for t,c in enumerate(row):
   r=back[inv*(c-b)%83]
   if r==prev:return None
   a=lookup.get((r-x)%83)
   if a is None and prev is not None and r==(prev+1)%83:a=lookup.get((prev-x)%83)
   if a is None:return None
   expected=(x+steps[a])%83
   if expected==prev:expected=(expected+1)%83
   if expected!=r:return None
   body.append(a);prev=r;x=(q+RATE[j]*(t+1))%83 if a==AA[j]-1 else r
  out.append(body)
 return out
