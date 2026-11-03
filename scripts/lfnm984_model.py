"""CL puzzle actions, copied explicitly from the pinned968/974 definition."""
from lfnm984_common import *
@functools.lru_cache(None)
def action(a,w,N=83,A=27):
 bank=list(range(0,3*A,3));other=[i for i in range(N)if i not in bank];T=list(range(N))
 for group in [bank,other]:
  n=len(group);route=sorted(range(n),key=lambda r:((r+a+3*w)%5,(r+2*w+a//3)%n))
  for r,s in enumerate(group):T[s]=group[route[(route.index(r)+1+a%3)%n]]
 return tuple(T[(i+1)%N]for i in range(N))
def encode(w,q,text,N=83,A=27):
 initial=[q.index(p)for p in range(N)];out=[]
 for body in text:
  d=initial[:];row=[]
  for a in body:
   row.append(d[3*a]);P=action(a,w[a%4],N,A);d=[d[p]for p in P]
  out.append(row)
 return out
def decode(w,q,ct,N=83,A=27):
 out=[]
 for body in ct:
  d=[q.index(p)for p in range(N)];row=[]
  for y in body:
   p=d.index(y)
   if p%3 or p>=3*A:return None
   a=p//3;row.append(a);P=action(a,w[a%4],N,A);d=[d[p]for p in P]
  out.append(row)
 return out
def fixed968(k):
 d=[base+(p-base+k[g])%n for p in range(83)for g,base,n in [(0,0,28),(1,28,28),(2,56,27)]if base<=p<base+n]
 return[d.index(y)for y in range(83)]
def naming974(word,N=83):
 v=['abcdefghijklmnopqrstuvwxyzäöå'.index(c)+1 for c in word];h=len(v)
 front=list(dict.fromkeys((3*(a-1)+q)%N for a in v for q in range(3)))
 d=front+[x for x in range(N)if x not in front]
 d=[d[i]for c in sorted(range(h),key=lambda c:(v[c],c))for i in range(c,N,h)]
 return[d.index(y)for y in range(N)]
