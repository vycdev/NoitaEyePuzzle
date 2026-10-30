"""Two separate passage graph routes; graph edges are positions, never symbols."""
from collections import Counter,deque
L=(98,102,117,101,136,123,118,119,113);OFF=[sum(L[:i]) for i in range(9)]; N=sum(L)
def edges(H):
 E=set()
 for h in H:
  i,j=h['i'],h['j']; a,b,c,d=h['start'],h['end'],h['other_start'],h['other_end']; assert 0<=i<j<9 and 0<=a<b<=L[i] and 0<=c<d<=L[j] and b-a==d-c==h['length']
  E.update((OFF[i]+x,OFF[j]+y) for x,y in zip(range(a,b),range(c,d)))
 return E
def uf(E):
 p=list(range(N));sz=[1]*N
 def root(x):
  while p[x]!=x:p[x]=p[p[x]];x=p[x]
  return x
 for a,b in E:
  x,y=root(a),root(b)
  if x!=y:
   if sz[x]<sz[y]:x,y=y,x
   p[y]=x;sz[x]+=sz[y]
 sizes=[sz[x] for x in range(N) if p[x]==x and sz[x]>1];return sum(sizes),len(sizes),sum(s-1 for s in sizes)
def bfs(E):
 adj={}
 for x,y in E:adj.setdefault(x,[]).append(y);adj.setdefault(y,[]).append(x)
 seen=set();sizes=[]
 for x in adj:
  if x in seen:continue
  seen.add(x);q=deque([x]);n=0
  while q:
   u=q.popleft();n+=1
   for v in adj[u]:
    if v not in seen:seen.add(v);q.append(v)
  sizes.append(n)
 return sum(sizes),len(sizes),sum(s-1 for s in sizes)
def recount(H):
 e=edges(H);a=uf(e);b=bfs(e);assert a==b;return len(H),*a
