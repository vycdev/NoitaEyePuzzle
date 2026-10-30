"""Literal traversal oracle for lag vectors and passage graph."""
from collections import defaultdict
from itertools import combinations
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def oracle(S,H):
 hits=[0]*64;op=[0]*64
 for a,b in combinations(S,2):
  d=0
  for x,y in zip(a,b):
   if x!=y:break
   d+=1
  if d==0 or d==min(len(a),len(b)):continue
  for k in range(1,65):
   if d+k<min(len(a),len(b)):op[k-1]+=1;hits[k-1]+=int(a[d+k]==b[d+k])
 arcs=[];adj=defaultdict(list);offset=defaultdict(set);extras=[]
 for i,h in enumerate(H):
  extras.append((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS);offset[h['i'],h['j']].add(h['offset']);f=dict(h['arrows'])
  for e in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)]:arcs.append(e);adj[e[0]].append(e)
 nc=0
 for i,j in combinations(range(len(H)),2):
  if extras[i] or extras[j]:
   f,g=dict(H[i]['arrows']),dict(H[j]['arrows'])
   for x in f:
    if x in g and g[x] in f and f[x] in g:nc+=int(f[g[x]]!=g[f[x]])
 best=bad=0
 for e in arcs:
  for f in adj[e[1]]:
   if f[1]==e[0]:continue
   for g in adj[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]); hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if hi<=lo:continue
    vals={x for x in S[e[0]][lo:hi]};errors=sum(g[5][f[5][e[5][x]]]!=x for x in vals);bad+=errors
    if errors==0:best=max(best,len(vals))
 found=nodes=0;unknown=False;stack=[]
 # Preserve root/adjacency order for cutoff at 70; exact graph values below cutoff.
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]<=root:continue
   stack=[(root,e[1],frozenset((root,e[1])),e[4],e[2],e[3],e[6],e[6],1,0)]
   while stack:
    a,b,seen,shift,lo,hi,first,prev,depth,index=stack.pop()
    if index==0:
     nodes+=1
     if nodes>20000000:unknown=True;break
    if index>=len(adj[b]):continue
    stack.append((a,b,seen,shift,lo,hi,first,prev,depth,index+1));e=adj[b][index]
    if e[6]==(prev^1):continue
    low=max(lo,e[2]-shift);high=min(hi,e[3]-shift)
    if low>=high:continue
    if e[1]==a:
     if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):found+=1
    elif depth+1<8 and e[1]>a and e[1] not in seen:stack.append((a,e[1],seen|{e[1]},shift+e[4],low,high,first,e[6],depth+1,0))
    if found>=70:break
   if unknown or found>=70:break
  if unknown or found>=70:break
 return {'lag_counts':hits,'opportunities':op,'graph':{'passages':len(H),'extras':sum(extras),'offsets':max(map(len,offset.values()),default=0),'closures':found,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT','noncommuting':nc,'triangles':best,'conflicts':bad}}
