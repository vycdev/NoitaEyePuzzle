"""Second physical lag recount and recursive, oriented graph audit."""
from itertools import combinations
import collections
from reducer import FLOORS, AE
from slow_discovery import slow_detect
def raw(S):
 h=[0]*64;o=[0]*64
 for lag in range(1,65):
  for a,b in combinations(S,2):
   i=0
   while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
   if 0<i and i+lag<min(len(a),len(b)):
    o[lag-1]+=1;h[lag-1]+=a[i+lag]==b[i+lag]
 return h,o
def graph(S,H):
 paths=[];by=collections.defaultdict(list);offsets=collections.defaultdict(set);maps=[]
 for k,h in enumerate(H):
  m=dict(h['arrows']);maps.append(m);offsets[h['i'],h['j']].add(h['offset'])
  for a,b,l,r,d,f,code in [(h['i'],h['j'],h['start'],h['end'],h['offset'],m,k*2),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:u for u,v in m.items()},k*2+1)]:
   e=(a,b,l,r,d,f,code);paths.append(e);by[a].append(e)
 nc=0
 for i,f in enumerate(maps):
  for j,g in enumerate(maps[:i]):
   ai=tuple(H[i][k] for k in ('i','j','start','other_start','length'));aj=tuple(H[j][k] for k in ('i','j','start','other_start','length'))
   if ai in AE and aj in AE:continue
   for x in range(83):
    if x in f and x in g and g[x] in f and f[x] in g:nc+=int(f[g[x]]!=g[f[x]])
 best=bad=0
 for a in paths:
  for b in by[a[1]]:
   for c in by[b[1]]:
    if b[1]==a[0] or c[1]!=a[0] or a[4]+b[4]+c[4]:continue
    lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4]);labels=set(S[a[0]][lo:hi]) if lo<hi else set();fail=sum(c[5][b[5][a[5][x]]]!=x for x in labels);bad+=fail
    if not fail:best=max(best,len(labels))
 count=nodes=0;capped=False
 def walk(root,at,seen,offset,lo,hi,first,last,depth):
  nonlocal count,nodes,capped
  nodes+=1
  if nodes>20000000:capped=True;return
  for e in by[at]:
   if e[6]==last^1:continue
   l=max(lo,e[2]-offset);r=min(hi,e[3]-offset)
   if l>=r:continue
   if e[1]==root:
    if depth+1<=8 and offset+e[4]==0 and first<(e[6]^1):count+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:walk(root,e[1],seen|{e[1]},offset+e[4],l,r,first,e[6],depth+1)
   if capped or count>=69:return
 for root in range(len(S)):
  for e in by[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if capped or count>=69:break
  if capped or count>=69:break
 return {'passages':len(H),'extras':sum(tuple(h[k] for k in ('i','j','start','other_start','length')) not in AE for h in H),'max_offsets':max(map(len,offsets.values()),default=0),'closures':count,'closure_status':'UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad}
