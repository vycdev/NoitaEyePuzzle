"""Independent domain materialization, separate from decoding/enumeration."""
from engrt949_common import *
def routeof(w):return ROUTES.index(tuple(sorted(range(6),key=lambda j:(w[j],j))))
def routewords(A,r,fixed):
 route=ROUTES[r];w=[-1]*6
 def grow(d,lower):
  if d==6:yield tuple(w);return
  j=route[d];lower+=int(d>0 and route[d-1]>j)
  options=[fixed[j]]if fixed[j]>=0 else range(lower,A)
  for v in options:
   if lower<=v<A:w[j]=v;yield from grow(d+1,v)
 yield from grow(0,0)
def domainkeys(A,labels,fixed):
 return sorted(w+(m,o)for r,m,o in labels for w in routewords(A,r,fixed))
def totalroute(A,r):
 desc=sum(x>y for x,y in zip(ROUTES[r],ROUTES[r][1:]));return math.comb(A-desc+5,6)
def unrank(A,r,rank):
 q=ROUTES[r];des=[0]
 for i in range(1,6):des.append(des[-1]+int(q[i-1]>q[i]))
 w=[0]*6;lower=0
 for d,j in enumerate(q):
  lower+=int(d>0 and q[d-1]>j)
  for v in range(lower,A):
   n=5-d;room=A-v-(des[5]-des[d]);count=1 if n==0 else math.comb(room+n-1,n)if room>0 else 0
   if rank<count:w[j]=v;lower=v;break
   rank-=count
  else:raise ValueError('RANK_OUTSIDE_DOMAIN')
 assert rank==0
 return tuple(w)
def rankword(A,w):
 r=routeof(w);q=ROUTES[r];des=[0]
 for i in range(1,6):des.append(des[-1]+int(q[i-1]>q[i]))
 rank=0;lower=0
 for d,j in enumerate(q):
  lower+=int(d>0 and q[d-1]>j)
  for v in range(lower,w[j]):
   n=5-d;room=A-v-(des[5]-des[d]);rank+=1 if n==0 else math.comb(room+n-1,n)if room>0 else 0
  lower=w[j]
 return r,rank,totalroute(A,r)
