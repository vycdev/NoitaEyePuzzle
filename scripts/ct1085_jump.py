"""Copy register with an irregular, fixed public source jump codebook.
The interval-codebook controls are preserved in ct1085_models.py.
"""
import ct1085_models as interval
from ct1085_common import *
from functools import lru_cache
@lru_cache(None)
def steps(m,n=83,A=27):
 if not m.endswith('_JUMP')or n!=83:return tuple(range(1,A+1))
 candidates=[d for d in range(2,83)if d not in range(53,58)]
 return tuple([1]+sorted(candidates,key=lambda d:((d*d+3*d)%83,d))[:A-1])
def chart(m,b,n=83):return interval.chart(m.split('_')[0],b,n)
def phase(m,b,t,n=83,switch=49):return tuple(range(n))if t<switch else chart(m,b,n)
def encode(m,q,pt,sigma=None,n=83,A=27,fault=0,switch=49):
 sig=list(range(n))if sigma is None else sigma;out=[];s=q;D=steps(m,n,A)
 for b,row in enumerate(pt):
  if fault!=2 or b==0:s=q
  cy=[];ph=chart(m,b,n)
  for t,a in enumerate(row):
   if fault!=1:s=(s+D[a])%n
   cy.append(sig[s if t<switch else ph[s]])
   if fault==1:s=(s+D[a])%n
  if fault==3 and cy:cy[-1]=(cy[-1]+1)%n
  out.append(cy)
 return out

def decode_key(m,q,ct,sigma,n=83,A=27,switch=49):
 pos={y:x for x,y in enumerate(sigma)};invstep={d:a for a,d in enumerate(steps(m,n,A))};out=[]
 for b,row in enumerate(ct):
  s=q;pt=[];inv={y:x for x,y in enumerate(chart(m,b,n))}
  for t,y in enumerate(row):
   ns=pos[y]if t<switch else inv[pos[y]];a=invstep.get((ns-s)%n)
   if a is None:return None
   pt.append(a);s=ns
  out.append(pt)
 return out
