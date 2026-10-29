"""Independent implementation of the written two-sided maximal isomorph rule."""
from collections import defaultdict, deque

def cuts(S):
 def lcp(a,b):
  n=0
  for x,y in zip(a,b):
   if x!=y: break
   n+=1
  return n
 return [max([0]+[lcp(S[i],S[j]) for j in range(i)]) for i in range(len(S))]

def hits(S):
 C=cuts(S); H=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]
   for off in range(C[j]-len(a)+1,len(b)-C[i]):
    lo=max(C[i],C[j]-off); hi=min(len(a),len(b)-off)
    for s in range(lo,hi):
     f={}; inv={}; e=s; lit=0
     while e<hi:
      x,y=a[e],b[e+off]
      if (x in f and f[x]!=y) or (y in inv and inv[y]!=x): break
      f[x]=y;inv[y]=x;lit+=x==y;e+=1
     if e-s<24 or e-s-len(f)<3 or 4*lit>e-s: continue
     if s>lo:
      x,y=a[s-1],b[s-1+off]
      if (x not in f or f[x]==y) and (y not in inv or inv[y]==x): continue
     H.append((i,j,s,s+off,e-s))
 return H

def graph(lengths,H):
 starts=[]; n=0
 for z in lengths: starts.append(n); n+=z
 parent=list(range(n)); used=set()
 def root(x):
  while parent[x]!=x:
   parent[x]=parent[parent[x]];x=parent[x]
  return x
 for i,j,s,t,L in H:
  for d in range(L):
   x,y=starts[i]+s+d,starts[j]+t+d; used.update((x,y));parent[root(y)]=root(x)
 classes={root(x) for x in used};return len(used),len(classes),len(used)-len(classes)

def bfs(lengths,H):
 starts=[];n=0
 for z in lengths: starts.append(n);n+=z
 adj=defaultdict(set)
 for i,j,s,t,L in H:
  for d in range(L):
   x,y=starts[i]+s+d,starts[j]+t+d;adj[x].add(y);adj[y].add(x)
 seen=set(); comps=0
 for x in adj:
  if x in seen: continue
  comps+=1;seen.add(x);q=deque([x])
  while q:
   for y in adj[q.popleft()]:
    if y not in seen:seen.add(y);q.append(y)
 return len(seen),comps,len(seen)-comps
