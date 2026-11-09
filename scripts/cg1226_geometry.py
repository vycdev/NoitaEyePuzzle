"""Literal S2c equality closure and opening/mask inequality graph."""
from cg1226_models import *
from cg1226_stat import geometry
def union_geometry():
 off=[sum(L[:b]) for b in range(9)];par=list(range(1027))
 def find(x):
  while par[x]!=x:par[x]=par[par[x]];x=par[x]
  return x
 def union(a,b):par[find(b)]=find(a)
 s=read(G/'pins/SKELETON1221.json')
 for cells in s['levels']['S2c']:
  b,t=cells[0]
  for c,u in cells[1:]:union(off[b]+t,off[c]+u)
 cc=[[find(off[b]+t) for t in range(n)] for b,n in enumerate(L)];names,forks,edges=geometry();neq=[]
 for (a,b),f in forks.items():neq.append((cc[a][f],cc[b][f]))
 for t in [*range(24,28),*range(32,36)]:neq.append((cc[0][t],cc[1][t]))
 assert all(a!=b for a,b in neq)
 return cc,neq
def iid_packet(seed):
 cc,neq=union_geometry();roots=sorted(set(sum(cc,[])));adj={x:set() for x in roots}
 for a,b in neq:adj[a].add(b);adj[b].add(a)
 r=random.Random(seed);v={}
 for x in roots:v[x]=r.choice([a for a in range(27) if all(v.get(y)!=a for y in adj[x])])
 return [[v[x] for x in row]for row in cc]
