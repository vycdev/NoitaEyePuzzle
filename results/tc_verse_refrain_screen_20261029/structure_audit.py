"""Independent enumeration copied from step121, applied to saved synthetic packets."""
from collections import defaultdict
import time
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
TH={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def signature(h):return h['i'],h['j'],h['start'],h['other_start'],h['length']
def structure(q):
 H=q['H'];edges=[];adj=defaultdict(list);offsets=defaultdict(set)
 for k,h in enumerate(H):
  f=dict(h['arrows']);g={v:u for u,v in f.items()};offsets[h['i'],h['j']].add(h['offset'])
  for e in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*k),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],g,2*k+1)]:edges.append(e);adj[e[0]].append(e)
 nc=0
 for a in range(len(H)):
  f=dict(H[a]['arrows'])
  for b in range(a):
   if signature(H[a]) in AE and signature(H[b]) in AE:continue
   g=dict(H[b]['arrows'])
   for label in set(f)&set(g):
    fg=g.get(f[label]);gf=f.get(g[label])
    if fg is not None and gf is not None:nc+=fg!=gf
 tri=failures=0
 # Each rooted directed triangle has three independently selected detector edges.
 for root in range(9):
  for e in adj[root]:
   for f in adj[e[1]]:
    if f[1]==root:continue
    for g in adj[f[1]]:
     if g[1]!=root or e[4]+f[4]+g[4]!=0:continue
     lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
     if lo>=hi:continue
     labels=set(q['S'][root][lo:hi]);bad=sum(g[5][f[5][e[5][x]]]!=x for x in labels);failures+=bad
     if not bad:tri=max(tri,len(labels))
 cl=0;beg=time.monotonic()
 # Simple vertex cycles, root is smallest vertex, orientations deduplicated by codes.
 def walk(root,node,vertices,codes,offset,lo,hi):
  nonlocal cl
  assert time.monotonic()-beg<30,'independent closure cap'
  for e in adj[node]:
   if codes and e[6]==(codes[-1]^1):continue
   left=max(lo,e[2]-offset);right=min(hi,e[3]-offset)
   if left>=right:continue
   off=offset+e[4];chain=codes+(e[6],)
   if e[1]==root:
    if 2<=len(chain)<=8 and off==0 and chain<tuple(c^1 for c in reversed(chain)):cl+=1
   elif len(chain)<8 and e[1]>root and e[1] not in vertices:
    walk(root,e[1],vertices|{e[1]},chain,off,left,right)
   if cl>=69:return
 for root in range(9):
  walk(root,root,{root},(),0,0,len(q['S'][root]))
  if cl>=69:break
 z=dict(passages=len(H),extras=sum(signature(h) not in AE for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=cl,noncommuting=nc,triangle_agreements=tri,triangle_failures=failures)
 z['hits']={k:z[k]>=v for k,v in TH.items()};z['hits']['triangle_agreements'] &= failures==0
 return z

