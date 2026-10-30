"""Independent bounded rescans, extracted unchanged from authenticated611. No data imports."""
import collections,itertools,math
from types import SimpleNamespace
from common747 import FLOORS
T=SimpleNamespace(FLOORS=FLOORS)
def slow_detect(S):
 cuts=[]
 for i,a in enumerate(S):
  vals=[0]
  for b in S[:i]:
   d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   vals.append(d)
  cuts.append(max(vals))
 out=[]
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j]
   for off in range(1-len(a),len(b)):
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(a),len(b)-off)
    if hi-lo<24:continue
    previous=-1
    for start in range(lo,hi):
     f={};rev={};end=start;eq=0
     while end<hi:
      x,y=a[end],b[end+off]
      if (x in f and f[x]!=y) or(y in rev and rev[y]!=x):break
      f[x]=y;rev[y]=x;eq+=x==y;end+=1
     length=end-start
     if end!=previous and length>=24 and 4*eq<=length and length-len(f)>=3:
      out.append(dict(i=i,j=j,start=start,end=end,other_start=start+off,other_end=end+off,offset=off,length=length,strength=length-len(f),distinct=len(f),literal_equalities=eq,arrows=[list(x) for x in sorted(f.items())]))
     previous=end
 return out

def slow_floors(S,H):
 AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 isae=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
 maps=[dict(h['arrows']) for h in H];nc=0;offsets=collections.defaultdict(set);edges=[]
 for i,h in enumerate(H):
  f=maps[i];offsets[h['i'],h['j']].add(h['offset'])
  for j in range(i):
   if isae(h) and isae(H[j]):continue
   g=maps[j]
   for x in range(83):
    if x in f and x in g and g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{y:x for x,y in f.items()},2*i+1)])
 adj=collections.defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 best=bad=0
 for e in edges:
  a,b,s,t,d,f,code=e
  for z in adj[b]:
   if z[1]==a:continue
   for q in adj[z[1]]:
    if q[1]!=a or d+z[4]+q[4]:continue
    left=max(s,z[2]-d,q[2]-d-z[4]);right=min(t,z[3]-d,q[3]-d-z[4])
    labels=set(S[a][left:right]) if left<right else set()
    failures=sum(q[5][z[5][f[x]]]!=x for x in labels);bad+=failures
    if not failures:best=max(best,len(labels))
 # Iterative simple-cycle enumeration; root is least vertex and orientation counted once.
 closures=0;nodes=0
 for root in range(9):
  stack=[]
  for e in reversed(adj[root]):
   if e[1]>root:stack.append((e[1],frozenset((root,e[1])),e[4],e[2],e[3],e[6],e[6],1))
  while stack and closures<69:
   at,seen,d,lo,hi,first,last,depth=stack.pop();nodes+=1
   more=[]
   for e in adj[at]:
    if e[6]==(last^1):continue
    left=max(lo,e[2]-d);right=min(hi,e[3]-d)
    if left>=right:continue
    if e[1]==root:
     if depth+1<=8 and d+e[4]==0 and first<(e[6]^1):closures+=1
     if closures>=69:break
    elif depth+1<8 and e[1]>root and e[1] not in seen:more.append((e[1],seen|{e[1]},d+e[4],left,right,first,e[6],depth+1))
   stack.extend(reversed(more))
  if closures>=69:break
 r=dict(passages=len(H),extras=sum(not isae(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=closures,closure_status='AT_LEAST' if closures>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
 r['hits']={f:r[f]>=v and not(f=='triangle_agreements' and bad) for f,v in T.FLOORS.items()};r['joint']=all(r['hits'].values());return r

def slow_lags(S):
 hits=[0]*64;opp=[0]*64
 for i in range(9):
  for j in range(i):
   a,b=S[i],S[j];d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   if not 0<d<min(len(a),len(b)):continue
   for pos in range(d+1,min(len(a),len(b),d+65)):
    k=pos-d-1;opp[k]+=1;hits[k]+=a[pos]==b[pos]
 return hits,opp

