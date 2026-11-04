"""Alphabet-only copies of 981 CL and 988/991 original-chart action laws."""
from nfn994_common import *
PRIORS=['M61_A4','M63_G1','CL','M61_A1']
def domains(model,n):
 if model=='CL':return[list(range(n))for _ in range(4)]
 if model=='M63_G1':return[[0]for _ in range(4)]
 return[list(range(n if model=='M61_A4' else 42-n)),list(range(n)),[0],[0]]
def chart(readers):
 H=[None]*83
 for a,r in enumerate(readers):H[3*a]=r
 rest=iter(p for p in range(83)if p not in readers)
 for p in range(83):
  if H[p]is None:H[p]=next(rest)
 assert sorted(H)==list(range(83));return H
@functools.lru_cache(None)
def action(model,w,a,n):
 x,k=w[:2]
 if model=='CL':
  bank=list(range(0,3*n,3));other=[p for p in range(83)if p not in bank];T=list(range(83));v=w[a%4]
  for group in [bank,other]:
   m=len(group);route=sorted(range(m),key=lambda r:((r+a+3*v)%5,(r+2*v+a//3)%m))
   for i in range(m):T[group[route[i]]]=group[route[(i+1+a%3)%m]]
  return tuple(T[(p+1)%83]for p in range(83))
 if model=='M63_G1':H=chart(list(range(1,n+1)));old=[(p+a+1)%83 for p in range(83)]
 else:
  H=chart([2*((b+k)%n)for b in range(n)]);b=(a+k)%n
  if b==0:old=[(p+1)%83 for p in range(83)]
  elif model=='M61_A1':
   slope=1 if b%2==0 else -1;v=2*((b+x)%(42-n))+(1 if slope==1 else 2*n-1);old=[(slope*p+v)%83 for p in range(83)]
  else:
   bank=list(range(0,2*n,2));P=list(range(83))
   for group in [bank,[p for p in range(83)if p not in bank]]:
    z=(b+x)%len(group)if group==bank else(3*b+x)%len(group)
    for i,p in enumerate(group):P[p]=group[(i+z)%len(group)]
   old=[P[(p+1)%83]for p in range(83)]
 inv=[H.index(p)for p in range(83)];return tuple(inv[old[H[p]]]for p in range(83))
def encode(model,w,q,pt,n):
 out=[]
 for body in pt:
  d=[q.index(p)for p in range(83)];row=[]
  for a in body:row.append(d[3*a]);d=[d[p]for p in action(model,tuple(w),a,n)]
  out.append(row)
 return out
def decode(model,w,q,ct,n):
 out=[]
 for body in ct:
  d=[q.index(p)for p in range(83)];row=[]
  for y in body:
   p=d.index(y)
   if p>=3*n or p%3:return None
   a=p//3;row.append(a);d=[d[p]for p in action(model,tuple(w),a,n)]
  out.append(row)
 return out
def table(model,n):
 path=G/'tables'/f'{model}_{n}.actions'
 with path.open('wb')as f:
  for w in itertools.product(*domains(model,n)):
   for a in range(n):f.write(bytes(action(model,w,a,n)))
 action.cache_clear();return dict(model=model,n=n,keys=math.prod(map(len,domains(model,n))),sha256=sha(path),bytes=path.stat().st_size)
