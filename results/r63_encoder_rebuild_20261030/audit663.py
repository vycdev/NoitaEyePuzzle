"""Alternate structural recount and position-based return counting."""
from collections import defaultdict
from itertools import combinations
from measure663 import REFERENCE,FLOORS

def recount(packet,cap=20000000):
 seq=packet['S'];H=packet['H'];edges=[];offsets=defaultdict(set);arrows=[]
 for k,h in enumerate(H):
  f=dict(h['arrows']);arrows.append(f);a,b=h['i'],h['j'];s,t=h['start'],h['other_start'];n=h['length'];d=t-s
  edges.append((a,b,s,s+n,d,f,2*k));edges.append((b,a,t,t+n,-d,{v:u for u,v in f.items()},2*k+1));offsets[a,b].add(d)
 ref=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']) in REFERENCE
 nc=0
 for i in range(len(H)):
  for j in range(i):
   if ref(H[i]) and ref(H[j]):continue
   a,b=arrows[i],arrows[j]
   for x in range(83):
    if x in a and x in b and a[x] in b and b[x] in a:nc+=int(a[b[x]]!=b[a[x]])
 by=defaultdict(list)
 for e in edges:by[e[0]].append(e)
 best=conf=0
 for a,b,c in ((a,b,c) for a in edges for b in by[a[1]] for c in by[b[1]] if b[1]!=a[0] and c[1]==a[0] and a[4]+b[4]+c[4]==0):
  positions=(t for t in range(a[2],a[3]) if b[2]<=t+a[4]<b[3] and c[2]<=t+a[4]+b[4]<c[3]);labels={seq[a[0]][t] for t in positions}
  wrong=sum(c[5][b[5][a[5][x]]]!=x for x in labels);conf+=wrong
  if not wrong:best=max(best,len(labels))
 count=nodes=0;capped=False
 for root in range(len(seq)):
  stack=[(e[1],frozenset((root,e[1])),e[4],e[2],e[3],e[6],e[6],1) for e in reversed(by[root]) if e[1]>root]
  while stack and count<69:
   node,seen,off,lo,hi,first,last,depth=stack.pop();nodes+=1
   if nodes>cap:capped=True;break
   nxt=[]
   for e in by[node]:
    if e[6]==(last^1):continue
    left=max(lo,e[2]-off);right=min(hi,e[3]-off)
    if left>=right:continue
    if e[1]==root:
     if depth<8 and off+e[4]==0 and first<(e[6]^1):count+=1
     if count>=69:break
    elif depth<7 and e[1]>root and e[1] not in seen:nxt.append((e[1],seen|{e[1]},off+e[4],left,right,first,e[6],depth+1))
   stack.extend(reversed(nxt))
  if capped or count>=69:break
 hits=[0]*64;op=[0]*64
 for i,j in combinations(range(len(seq)),2):
  a,b=seq[i],seq[j];limit=min(len(a),len(b));d=0
  while d<limit and a[d]==b[d]:d+=1
  if d==0 or d==limit:continue
  for l in range(1,65):
   if d+l>=limit:break
   op[l-1]+=1;hits[l-1]+=int(a[d+l]==b[d+l])
 cuts=[0,4,8,16,32,64];bh=[sum(hits[a:b]) for a,b in zip(cuts,cuts[1:])];bo=[sum(op[a:b]) for a,b in zip(cuts,cuts[1:])];s2=sum(hits[:32]);double=sum(a==b for line in seq for a,b in zip(line,line[1:]));status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT'
 r=dict(passages=len(H),extras=sum(not ref(h) for h in H),max_offsets=max((len(x) for x in offsets.values()),default=0),closures=count,closure_status=status,noncommuting=nc,triangle_agreements=best,triangle_failures=conf,lag_counts=hits,opportunities=op,bin_hits=bh,bin_opportunities=bo,doubles=double,S2=s2,E8=sum(hits[:8])/s2 if s2 else None)
 r['floor_hits']={f:r[f]>=n and (f!='closures' or status!='UNKNOWN') and (f!='triangle_agreements' or conf==0) for f,n in FLOORS.items()};r['J5']=all(r['floor_hits'].values());r['C5']=bool(r['J5'] and double==0 and 45<=s2<=95 and bo[0]>0 and bo[1]>0 and bh[0]*144<=bo[0]*6 and bh[1]*144>=bo[1]*8);return r
