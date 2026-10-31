"""Independent BFS event/feature recount, no production counter or UF calls."""
from common758 import L,OFF,fork,FEATURES
from collections import defaultdict,deque,Counter
from itertools import combinations

def recount(S,H):
 ev=[]
 for c in range(max(L)):
  remaining={i for i,n in enumerate(L)if c<n};nodes=[]
  while remaining:
   x=min(remaining);g={i for i in remaining if i==x or c<fork(i,x)};remaining-=g;nodes.append(tuple(sorted(g)))
  for a,b in combinations(nodes,2):
   i,j=a[0],b[0];lag=c-fork(i,j)
   if 1<=lag<=64 and S[i][c]==S[j][c]:ev.append((a,b,c,lag))
 adj=[set()for _ in range(sum(L))];mapn=set()
 def add(a,b):adj[a].add(b);adj[b].add(a)
 for i,j in combinations(range(9),2):
  for t in range(fork(i,j)):add(OFF[i]+t,OFF[j]+t)
 for h in H:
  for k in range(h['length']):
   a=OFF[h['i']]+h['start']+k;b=OFF[h['j']]+h['other_start']+k;add(a,b);mapn.update([a,b])
 comp={};groups={}
 for x in range(sum(L)):
  if x in comp:continue
  q=[x];g={x};comp[x]=x
  while q:
   for y in adj[q.pop()]:
    if y not in g:g.add(y);comp[y]=x;q.append(y)
  groups[x]=g
 out=[]
 for a,b,c,lag in ev:
  net=defaultdict(set)
  for a0,b0,c0,l0 in ev:
   if c0==c:net[a0[0]].add(b0[0]);net[b0[0]].add(a0[0])
  seen={a[0]};q=list(seen)
  while q:
   for y in net[q.pop()]:
    if y not in seen:seen.add(y);q.append(y)
  ts=[c0 for a0,b0,c0,l0 in ev if a0==a and b0==b]
  x,y=OFF[a[0]]+c,OFF[b[0]]+c;ra,rb=comp[x],comp[y];new=groups[ra]|groups[rb];near=triple=False
  if ra!=rb:
   for i,n in enumerate(L):
    for t in range(n):
     p=OFF[i]+t
     if p not in new:continue
     for d in(1,2):
      if t+d<n and p+d in new and comp[p]!=comp[p+d]:near=True
     if t+2<n and {p,p+1,p+2}<=new and len({comp[p],comp[p+1],comp[p+2]})>1:triple=True
  k=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4;sides=int(x in mapn)+int(y in mapn)
  f=[len(seen)]+[int(any(0<abs(t-c)<=d for t in ts))for d in(1,2,4)]+[len(ts)]+[int(k==j)for j in range(5)]+[int(sides==j)for j in range(3)]+[int(near),int(triple)]
  out.append(dict(i=a[0],j=b[0],c=c,x=f))
 return out
