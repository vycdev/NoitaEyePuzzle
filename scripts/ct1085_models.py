"""Explicit copy-transporting Noita puzzle machines, with arbitrary glyph names.
Public body/time registers are part of each fixed recipe, not fitted cribs.
"""
from ct1085_common import *
from functools import lru_cache
DESIGNS=['SLEEVE','BRAID','TRIAD','TOPDECK']
SWITCH=49
@lru_cache(None)
def chart(m,b,n=83):
 p=list(range(n))
 if b==0:return tuple(p)
 if m in ['SLEEVE','BRAID']:
  pairs=[(7*b)%(n-1)] if m=='SLEEVE' else [0] if b==1 else [2*k for k in range(n//2) if ((k*k+3*b*k+b*b)%11)<6]
  for x in pairs:p[x],p[x+1]=p[x+1],p[x]
 elif m=='TRIAD':
  starts=[0] if b==1 else [3*k for k in range(n//3) if ((k*k+5*b*k+b)%13)<8]
  for x in starts:p[x],p[x+1],p[x+2]=p[x+1],p[x+2],p[x]
 else:raise ValueError(m)
 # All local displacements have magnitude <=2. +28 guarantees a safe switch.
 shift=28 if n==83 else n//2
 return tuple((x+shift)%n for x in p)
def phase(m,b,t,n=83,switch=SWITCH):return tuple(range(n)) if t<switch else chart(m,b,n)
@lru_cache(None)
def deck_actions(n=83,A=27):
 bank=[3*a for a in range(A)] if n==83 else list(range(A))
 C=[(x+1)%n for x in range(n)];tau=list(range(n));tau[1],tau[4]=tau[4],tau[1]
 U=[C, [tau[x] for x in C]]
 return bank,U

def encode(m,q,pt,sigma=None,n=83,A=27,fault=0,switch=SWITCH):
 sigma=list(range(n)) if sigma is None else sigma;out=[];s=q;D=list(sigma)
 for b,row in enumerate(pt):
  if fault!=2 or b==0:s=q;D=list(sigma)
  cy=[]
  for t,a in enumerate(row):
   if m=='TOPDECK':
    bank,U=deck_actions(n,A)
    if fault==1:D=[D[x] for x in U[a%2]]
    cy.append(D[bank[a]])
    if fault!=1:D=[D[x] for x in U[a%2]]
   else:
    if fault!=1:s=(s+a+1)%n
    cy.append(sigma[phase(m,b,t,n,switch)[s]])
    if fault==1:s=(s+a+1)%n
  if fault==3 and cy:cy[-1]=(cy[-1]+1)%n
  out.append(cy)
 return out

def decode_key(m,q,ct,sigma,n=83,A=27,switch=SWITCH):
 pos={y:x for x,y in enumerate(sigma)};out=[]
 for b,row in enumerate(ct):
  s=q;pt=[];D=list(sigma)
  for t,y in enumerate(row):
   if m=='TOPDECK':
    bank,U=deck_actions(n,A);lookup={D[x]:a for a,x in enumerate(bank)}
    if y not in lookup:return None
    a=lookup[y];D=[D[x] for x in U[a%2]]
   else:
    inv={y:x for x,y in enumerate(phase(m,b,t,n,switch))};ns=inv[pos[y]];a=(ns-s)%n-1
    if not 0<=a<A:return None
    s=ns
   pt.append(a)
  out.append(pt)
 return out
