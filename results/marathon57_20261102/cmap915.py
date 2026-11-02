"""Exact function copied from step911, without its experiment imports."""
from observe901 import *
def encrypted_map(ct):
 # Independently apply frozen ciphertext isomorph discovery and its merged map.
 a,_=pack(ct);hits=(Hit*2000)();nh=NAT.discover(a,hits,2000);assert nh>=0
 uf=list(range(1027));off=[sum(L[:i])for i in range(9)];groups=collections.defaultdict(list)
 def root(x):
  while uf[x]!=x:uf[x]=uf[uf[x]];x=uf[x]
  return x
 for h in hits[:nh]:
  groups[h.i,h.j,h.d].append((h.s,h.t))
  for t in range(h.s,h.t):
   x,y=root(off[h.i]+t),root(off[h.j]+t+h.d)
   if x!=y:uf[y]=x
 merged=0
 for spans in groups.values():
  end=-1
  for s,t in sorted(spans):
   if s>=end:merged+=1
   end=max(end,t)
 gg=collections.defaultdict(list)
 for b in range(9):
  for t in range(L[b]):gg[root(off[b]+t)].append(b)
 gg=[v for v in gg.values()if len(v)>1];used=set(b for v in gg for b in v)
 R=sum(map(len,gg));J=len(gg);largest=max(map(len,gg),default=0);unused=9-len(used);conf=all(set(v)<={0,1,2}or set(v)<={4,6,7,8}for v in gg)
 return dict(MAPW=merged>=12 and largest<=5 and unused>=2 and conf and 327<=R<=399 and 100<=J<=122,M=merged,R=R,J=J,largest=largest,unused=unused,confined=conf,hits=nh)
