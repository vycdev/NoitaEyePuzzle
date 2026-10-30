"""Independent alignment-graph and post-fork lag measurements for step 719."""
from collections import defaultdict, deque
from itertools import combinations
L=(98,102,117,101,136,123,118,119,113)
O=[sum(L[:i]) for i in range(9)]
def alignment_edges(passages):
 for h in passages:
  a,b=h['i'],h['j']; x,y,n=h['start'],h['other_start'],h['length']
  assert 0<=a<b<9 and h['end']==x+n and h['other_end']==y+n and 0<=x<x+n<=L[a] and 0<=y<y+n<=L[b]
  for t in range(n):yield O[a]+x+t,O[b]+y+t
def components_union(es):
 parent={}
 def find(x):
  parent.setdefault(x,x)
  while parent[x]!=x:
   parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b in es:
  x,y=find(a),find(b)
  if x!=y:parent[x]=y
 counts=defaultdict(int)
 for x in parent:counts[find(x)]+=1
 return sum(n>1 for n in counts.values())
def components_bfs(es):
 links=defaultdict(set)
 for a,b in es:links[a].add(b);links[b].add(a)
 unseen=set(links); count=0
 while unseen:
  start=unseen.pop(); q=deque([start]);n=1
  while q:
   for v in links[q.popleft()]:
    if v in unseen:unseen.remove(v);q.append(v);n+=1
  count+=n>1
 return count
def lags_pairs(seqs):
 hits=[0]*64; opportunities=[0]*64
 for a,b in combinations(seqs,2):
  n=min(len(a),len(b));f=next((i for i in range(n) if a[i]!=b[i]),None)
  if f is None or f==0:continue
  for lag in range(1,min(65,n-f)):
   opportunities[lag-1]+=1;hits[lag-1]+=a[f+lag]==b[f+lag]
 return hits,opportunities
def lags_columns(seqs):
 pairs=[]
 for i in range(len(seqs)):
  for j in range(i+1,len(seqs)):
   a,b=seqs[i],seqs[j];n=min(len(a),len(b));f=0
   while f<n and a[f]==b[f]:f+=1
   if 0<f<n:pairs.append((a,b,f,n))
 return ([sum(a[f+k]==b[f+k] for a,b,f,n in pairs if f+k<n) for k in range(1,65)], [sum(f+k<n for a,b,f,n in pairs) for k in range(1,65)])
def gates(f,h,o):
 s=sum(h[:32]);g=(f['passages']>=18 and f['extras']>=13 and f['closures']>=69 and f['closure_status']!='UNKNOWN' and f['noncommuting']>=119 and f['triangle_agreements']>=25 and f['triangle_failures']==0)
 band=45<=s<=95; early=bool(sum(o[:4])) and sum(h[:4])*144<=6*sum(o[:4]); nextbin=bool(sum(o[4:8])) and sum(h[4:8])*144>=8*sum(o[4:8])
 return dict(J=None,S2=s,G=g,band=band,early=early,next=nextbin,C=g and band and early and nextbin)
