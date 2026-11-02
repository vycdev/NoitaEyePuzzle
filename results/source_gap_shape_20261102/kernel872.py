"""Exact finite-state iid kernel, including committed-letter/reader dependence."""
from common872 import *
import numpy as np

def probability(key,gmax=12):
 pull=np.asarray(key['actions'],int);A,N=pull.shape;U=np.argsort(pull,axis=1);d=key['d'];r=key.get('r',1);rd=np.asarray(key['read'],int)
 b=np.zeros(N);b[rd]=1;M=np.zeros((N,N))
 for u in U:M[np.arange(N),u]+=1/A
 out=[];v=b.copy()
 for g in range(1,gmax+1):
  v=M@v
  if g<=d:p=float(b@v/A**2)
  else:
   tail=b.copy()
   for _ in range(g-d-1):tail=M@tail
   w=np.zeros((A,N));w[0]=tail
   for coefficient in reversed([r]*d+[1]):
    z=np.zeros_like(w)
    for a,u in enumerate(U):z+=np.roll(w[:,u],coefficient*a,axis=0)/A
    w=z
   p=float(w[np.arange(A),rd[(np.arange(A)+r*d)%A]].sum()/A)
  out.append(p)
 return np.array(out)

def matrix_proxy(key,gmax=12):
 U=np.asarray(key['actions']);A,N=U.shape;b=np.isin(np.arange(N),key['read']).astype(float);v=b.copy();out=[]
 for _ in range(gmax):v=v[U].mean(axis=0);out.append(float(b@v/A**2))
 return np.array(out)

def redraw(bank,sx,sy,gmax=12,cycle_step=1):
 N=83;A=len(bank);b=np.isin(np.arange(N),bank).astype(float);v=b.copy();out=[]
 for _ in range(gmax):
  w=v[(np.arange(N)+cycle_step)%N];v=w.copy()
  for sup in [sx,sy]:
   n=len(sup);m=min(3,n//2);alpha=2*m/n if n else 0
   if n>1:v[sup]=(1-alpha)*w[sup]+alpha*(sum(w[sup])-w[sup])/(n-1)
  out.append(float(b@v/A**2))
 return np.array(out)

def region(gaps):return bool(2<=gaps[0]<=8 and 3<=gaps[1]<=15 and 18<=gaps[2]<=34)

def start_probability(key,t,gmax=12):
 """Exact iid return probabilities at t<d after reset with an empty FIFO."""
 d=key['d']
 if t>=d:return probability(key,gmax)
 pull=np.asarray(key['actions'],int);A,N=pull.shape;U=np.argsort(pull,axis=1);iv=np.argsort(key['S']);r=key.get('r',1);rd=np.asarray(key['read']);b=np.zeros(N);b[rd]=1;M=np.zeros((N,N))
 for u in U:M[np.arange(N),u]+=1/A
 out=[]
 for g in range(1,gmax+1):
  k=min(g,d-t)
  if g<=d:
   v=b.copy()
   for _ in range(g-k):v=M@v
   for _ in range(k):v=v[iv]
   p=float(b@v/A**2)
  else:
   v=b.copy()
   for _ in range(g-d-1):v=M@v
   w=np.zeros((A,N));w[0]=v
   for coef in reversed([r]*t+[1]):
    z=np.zeros_like(w)
    for a,u in enumerate(U):z+=np.roll(w[:,u],coef*a,axis=0)/A
    w=z
   sites=rd[(np.arange(A)+r*t)%A]
   for _ in range(k):sites=iv[sites]
   p=float(w[np.arange(A),sites].sum()/A)
  out.append(p)
 return np.asarray(out)

def expected_counts(key,gmax=12,lengths=L):
 """Exact finite reset-message iid counts, including every startup clock."""
 d=key['d'];p=probability(key,gmax);out=np.zeros(gmax)
 for g in range(1,gmax+1):out[g-1]=sum(max(0,n-g-d)for n in lengths)*p[g-1]
 for t in range(min(d,max(lengths))):
  ps=start_probability(key,t,gmax)
  for g in range(1,gmax+1):out[g-1]+=sum(t<n-g for n in lengths)*ps[g-1]
 return out
