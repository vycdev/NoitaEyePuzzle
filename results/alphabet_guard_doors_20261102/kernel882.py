"""Exact unredirected iid kernel for independent action delay/naming window.
Guard effects are measured independently; this function refuses a live guard.
"""
import numpy as np
L=[98,102,117,101,136,123,118,119,113]
def at(key,t,g):
 A=len(key['read']);N=len(key['S']);d=key['d'];w=key['window'];rd=np.array(key['read']);iv=np.argsort(np.array(key['actions']),axis=1);siv=np.argsort(key['S']);b=np.zeros(N);b[rd]=1
 clocks=list(range(t,t+g));letters=[j-d for j in clocks if j>=d];early=set(range(max(0,t-w),t+1));offset=min(t,w)
 if early-set(letters):
  v=b.copy()
  for j in reversed(clocks):v=v[siv]if j<d else v[iv].mean(axis=0)
  return float(b@v/A**2)
 # All early-reader letters occur once among the iid action letters.
 dp=np.zeros((A,N));dp[0]=b
 for j in reversed(clocks):
  if j<d:dp=dp[:,siv]
  else:
   coef=int(j-d in early);z=np.zeros_like(dp)
   for a,u in enumerate(iv):z+=np.roll(dp[:,u],coef*a,axis=0)/A
   dp=z
 return float(dp[np.arange(A),rd[(np.arange(A)+offset)%A]].sum()/A)
def expected_counts(key,gmax=12,lengths=L):
 if key.get('physical_guard_kernel',False):raise ValueError('guard requires augmented state; unredirected kernel cannot silently grade it')
 d=key['d'];w=key['window'];start=max(d,w)+1;out=[]
 for g in range(1,gmax+1):
  stat=at(key,start,g);v=sum(max(0,n-g-start)for n in lengths)*stat
  for t in range(start):v+=sum(t<n-g for n in lengths)*at(key,t,g)
  out.append(v)
 return np.array(out)
def bank_counts(key,gmax=12):
 A=len(key['read']);b=np.zeros(len(key['S']));b[key['read']]=1;iv=np.argsort(key['actions'],axis=1);v=b.copy();out=[]
 for g in range(1,gmax+1):v=v[iv].mean(axis=0);out.append(float(b@v/A**2))
 return np.array(out)
