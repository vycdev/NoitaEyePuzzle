"""Slow independent position and closed-walk recount for the eight held-back audits."""
from itertools import combinations,product
from collections import defaultdict
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def recount(S,H):
 hit=[];opp=[]
 for lag in range(1,65):
  h=o=0
  for i,j in combinations(range(9),2):
   x,y=S[i],S[j];d=next((n for n in range(min(len(x),len(y))) if x[n]!=y[n]),min(len(x),len(y)))
   if 0<d<min(len(x),len(y)) and d+lag<min(len(x),len(y)):o+=1;h+=x[d+lag]==y[d+lag]
  hit.append(h);opp.append(o)
 arrows=[dict(x['arrows']) for x in H];nc=0
 for i,j in combinations(range(len(H)),2):
  a,b=H[i],H[j]
  if all((h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE for h in (a,b)):continue
  f,g=arrows[i],arrows[j]
  for x in range(83):
   if x in f and x in g and g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:nc+=1
 edges=[];adj=defaultdict(list); offsets=defaultdict(set)
 for i,h in enumerate(H):
  f=arrows[i];offsets[h['i'],h['j']].add(h['offset'])
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)])
 for e in edges:adj[e[0]].append(e)
 best=conflicts=0
 for e in edges:
  for f in adj[e[1]]:
   for g in adj[f[1]]:
    if f[1]==e[0] or g[1]!=e[0] or e[4]+f[4]+g[4]:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if lo>=hi:continue
    wrong=sum(g[5][f[5][e[5][x]]]!=x for x in set(S[e[0]][lo:hi]));conflicts+=wrong
    if not wrong:best=max(best,len(set(S[e[0]][lo:hi])))
 # Explicit stack instead of recursive traversal; stop only after 69 certificates.
 count=0
 for root in range(9):
  stack=[]
  for e in reversed(adj[root]):
   if e[1]>root:stack.append((e[1],frozenset((root,e[1])),e[4],e[2],e[3],e[6],e[6],1,0))
  while stack and count<69:
   at,seen,delta,lo,hi,first,last,depth,index=stack.pop()
   if index>=len(adj[at]):continue
   stack.append((at,seen,delta,lo,hi,first,last,depth,index+1))
   e=adj[at][index]
   if e[6]==(last^1):continue
   l=max(lo,e[2]-delta);u=min(hi,e[3]-delta)
   if l>=u:continue
   if e[1]==root:
    if depth+1<=8 and delta+e[4]==0 and first<(e[6]^1):count+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:stack.append((e[1],seen|{e[1]},delta+e[4],l,u,first,e[6],depth+1,0))
  if count>=69:break
 result={'lag_counts':hit,'opportunities':opp,'S2':sum(hit[:32]),'E8':sum(hit[:8])/sum(hit[:32]) if sum(hit[:32]) else None,'passages':len(H),'extras':sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in AE for h in H),'max_offsets':max((len(v) for v in offsets.values()),default=0),'closures':count,'noncommuting':nc,'triangle_agreements':best,'triangle_failures':conflicts}
 return result
