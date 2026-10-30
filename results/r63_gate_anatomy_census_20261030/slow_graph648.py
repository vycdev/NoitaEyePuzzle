"""Independent explicit-position and iterative cycle recount on sampled blocks."""
import collections,itertools
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def recount(S,H,cap=20_000_000):
 edges=[]; maps=[]; offs=collections.defaultdict(set);special=[]
 for n,h in enumerate(H):
  a,b=h['i'],h['j'];p,q=h['start'],h['other_start'];length=h['length'];f={};g={}
  for k in range(length):
   x,y=S[a][p+k],S[b][q+k]
   assert (x not in f or f[x]==y) and (y not in g or g[y]==x)
   f[x]=y;g[y]=x
  maps.append(f);d=q-p;offs[a,b].add(d);special.append((a,b,p,q,length) in AE)
  edges.extend([(a,b,p,p+length,d,f,2*n),(b,a,q,q+length,-d,g,2*n+1)])
 nc=0
 for i in range(len(H)):
  for j in range(i):
   if special[i] and special[j]:continue
   x,y=maps[i],maps[j]
   for z in set(x)&set(y):
    if x[z] in y and y[z] in x and x[y[z]]!=y[x[z]]:nc+=1
 adj=collections.defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 best=bad=0
 for e in edges:
  for f in adj[e[1]]:
   if f[1]==e[0]:continue
   for g in adj[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if lo>=hi:continue
    seen=set();fail=0
    for pos in range(lo,hi):
     z=S[e[0]][pos]
     if z not in seen:
      seen.add(z);fail+=g[5][f[5][e[5][z]]]!=z
    bad+=fail
    if fail==0:best=max(best,len(seen))
 # Iterative DFS visits in exactly the frozen arc order, truncating at floor 69.
 count=nodes=0;unknown=False
 for root in range(len(S)):
  for initial in adj[root]:
   if initial[1]<=root:continue
   stack=[(initial[1],frozenset((root,initial[1])),initial[4],initial[2],initial[3],initial[6],initial[6],1,iter(adj[initial[1]]))];nodes+=1
   while stack and count<69:
    at,seen,shift,lo,hi,first,last,depth,it=stack[-1]
    try:e=next(it)
    except StopIteration:stack.pop();continue
    if e[6]==(last^1):continue
    lower=max(lo,e[2]-shift);upper=min(hi,e[3]-shift)
    if lower>=upper:continue
    v=e[1]
    if v==root:
     if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):count+=1
    elif depth+1<8 and v>root and v not in seen:
     nodes+=1
     if nodes>cap:unknown=True;break
     stack.append((v,seen|{v},shift+e[4],lower,upper,first,e[6],depth+1,iter(adj[v])))
   if unknown or count>=69:break
  if unknown or count>=69:break
 return dict(passages=len(H),extras=len(H)-sum(special),max_offsets=max((len(x) for x in offs.values()),default=0),closures=count,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
