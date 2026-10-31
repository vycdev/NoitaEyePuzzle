from common758 import *

def base_edges(H):
 a=edges(H)
 for i,j in itertools.combinations(range(9),2):a.extend((OFF[i]+t,OFF[j]+t)for t in range(fork(i,j)))
 return a

def violations(es,sites,mode):
 adj=collections.defaultdict(list)
 for a,b in es:adj[a].append((b,None));adj[b].append((a,None))
 for k,(i,j,t)in enumerate(sites):
  a,b=OFF[i]+t,OFF[j]+t;adj[a].append((b,k));adj[b].append((a,k))
 comp={}
 for x in range(sum(L)):
  if x in comp:continue
  q=[x];comp[x]=x
  while q:
   for y,k in adj[q.pop()]:
    if y not in comp:comp[y]=x;q.append(y)
 def path(a,b):
  q=collections.deque([a]);prev={a:None}
  while b not in prev:
   x=q.popleft()
   for y,k in adj[x]:
    if y not in prev:prev[y]=(x,k);q.append(y)
  out=set();x=b
  while prev[x]is not None:
   x,k=prev[x]
   if k is not None:out.add(k)
  return out
 bad=[];cuts=[]
 for i,n in enumerate(L):
  for t in range(n):
   x=OFF[i]+t
   if mode=='triples':
    if t+2<n and comp[x]==comp[x+1]==comp[x+2]:bad.append([i,t,t+1,t+2]);cuts.append(path(x,x+1)|path(x+1,x+2))
   else:
    for d in(1,2):
     if t+d<n and comp[x]==comp[x+d]:bad.append([i,t,t+d]);cuts.append(path(x,x+d))
 return bad,cuts

def minhit(cuts):
 cuts=sorted(set(frozenset(x)for x in cuts),key=lambda x:(len(x),tuple(sorted(x))));assert all(cuts),'baseline violation cannot be removed by sites'
 cuts=[c for i,c in enumerate(cuts)if not any(d<c for d in cuts[:i])];best=set.union(set(),*(set(c)for c in cuts))
 def search(todo,chosen):
  nonlocal best
  if not todo:
   if len(chosen)<len(best)or(len(chosen)==len(best)and sorted(chosen)<sorted(best)):best=chosen
   return
  if len(chosen)>=len(best):return
  pivot=min(todo,key=lambda c:(len(c),tuple(sorted(c))))
  for x in sorted(pivot):search([c for c in todo if x not in c],chosen|{x})
 search(cuts,set());return sorted(best)

def minimum_remove(sites,H,mode):
 es=base_edges(H);bad,cuts=violations(es,sites,mode);original=bad;cuts=list(cuts);iterations=0
 if not bad:return dict(minimum=0,removed=[],forbidden_before=0,forbidden_after=0,iterations=0,optimality='No violation')
 while True:
  if any(not c for c in cuts):return dict(minimum=None,removed=[],removed_indices=[],forbidden_before=len(original),forbidden_after=None,iterations=iterations,optimality="BASELINE_ALREADY_FORCES_TARGET; no site deletion can clear it",path_cuts=[sorted(x)for x in cuts])
  rem=minhit(cuts);kept=[h for k,h in enumerate(sites)if k not in rem];remaining,newcuts=violations(es,kept,mode);iterations+=1
  if not remaining:return dict(minimum=len(rem),removed=[sites[k]for k in rem],removed_indices=rem,forbidden_before=len(original),forbidden_after=0,iterations=iterations,optimality='Exact path hitting-set lower bound equals independently checked feasible deletion size',path_cuts=[sorted(x)for x in cuts])
  ix=[k for k in range(len(sites))if k not in rem];cuts += [{ix[k]for k in c}for c in newcuts]
  assert iterations<1000

def raw_sites(S):return[(i,j,t)for i,j in itertools.combinations(range(9),2)for t in range(fork(i,j)+1,min(L[i],L[j],fork(i,j)+65))if S[i][t]==S[j][t]]
