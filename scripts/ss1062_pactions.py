import sys;sys.dont_write_bytecode=True
"""Frozen A4 adapter, parameterized as in1004; no source or Eye access."""
from ss1062_pcommon import *
def readers(A,N=83):return [3*a for a in range(A)] if A<=27 and 3*(A-1)<N else [N*a//A for a in range(A)]
@functools.lru_cache(None)
def pull(model,w,a,A=27,N=83):
 assert model=='M61_A4'
 x,k=w[:2];b=(a+k)%A;rs=readers(A,N);H=[-1]*N
 for c in range(A):H[rs[c]]=2*((c+k)%A)
 rest=iter(p for p in range(N)if p not in H)
 for p in range(N):
  if H[p]<0:H[p]=next(rest)
 inv=[H.index(p)for p in range(N)];P=list(range(N));bank=list(range(0,2*A,2))
 if b:
  for group in [bank,[p for p in range(N)if p not in bank]]:
   z=b+x if group==bank else 3*b+x
   for i,p in enumerate(group):P[p]=group[(i+z)%len(group)]
 return tuple(inv[P[(H[p]+1)%N]]for p in range(N))
def write_table(A,N=83):
 p=G/f'A{A}_N{N}.actions';data=bytes(v for x,k in itertools.product(range(A),repeat=2)for a in range(A)for v in pull('M61_A4',(x,k,0,0),a,A,N));p.write_bytes(data)
 return dict(path=str(p),sha256=sha(p),bytes=len(data),A=A,N=N)
def decode(w,q,ct,A,N=83):
 if sorted(q)!=list(range(N)):return None
 out=[];rs=readers(A,N)
 for c in ct:
  d=list(range(N));row=[]
  for lab in c:
   j=next((a for a in range(A)if d[rs[a]]==q[lab]),None)
   if j is None:return None
   row.append(j);d=[d[p]for p in pull('M61_A4',tuple(w),j,A,N)]
  out.append(row)
 return out
