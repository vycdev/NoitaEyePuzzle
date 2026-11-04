"""Frozen expansion: public clock rotations and space-triggered resynchronizers.

These are new members and new plants, not retries of the first16 screens.
"""
from rsync997_common import *
import rsync997_models as B
IDS=B.IDS+['FC_ROT'+str(r)for r in[1,2,4,5,7,11,13,17]]+['SPACE_'+str(j)for j in range(8)]
AA=B.AA+[27,30]*4+[27,30]*4
DOMAIN=B.DOMAIN
RATES=[1,2,4,5,7,11,13,17]
def unpack(k):return B.unpack(k)
def raw(j,a,h,t,q):
 if j<16:return B.raw(j,a,h,t,q)
 u=(a+B.context(j-16,h)+q+(t//2)*RATES[j-16])%41
 return(82 if u==40 and(h[0]+h[2])%2 else 41+u)if t%2 else u

def encode(j,key,pt):
 if j<16:return B.encode(j,key,pt)
 m,q,b=unpack(key);out=[]
 for row in pt:
  h=[0]*3;body=[];state=q;prev=82
  for t,a in enumerate(row):
   if j<24:r=raw(j,a,h,t,q)
   else:
    rank=(state+a)%82;r=rank+(rank>=prev)
    state=q if a==AA[j]-1 else(state+B.context(j-24,[a,a,(t%3)])+a+1)%82
    prev=r
   body.append((m*r+b)%83);h=h[1:]+[a]
  out.append(body)
 return out

def decode(j,key,ct):
 if j<16:return B.decode(j,key,ct)
 m,q,b=unpack(key);inv=pow(m,-1,83);out=[]
 for row in ct:
  h=[0]*3;body=[];state=q;prev=82
  for t,c in enumerate(row):
   r=(inv*(c-b))%83
   if j<24:
    if t%2:
     if r<41:return None
     u=40 if r==82 else r-41
    else:
     if r>40:return None
     u=r
    a=(u-B.context(j-16,h)-q-(t//2)*RATES[j-16])%41
    if a>=AA[j]or raw(j,a,h,t,q)!=r:return None
   else:
    if r==prev:return None
    rank=r-(r>prev);a=(rank-state)%82
    if a>=AA[j]:return None
    state=q if a==AA[j]-1 else(state+B.context(j-24,[a,a,(t%3)])+a+1)%82
    prev=r
   body.append(a);h=h[1:]+[a]
  out.append(body)
 return out
facts=B.facts
