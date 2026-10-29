"""Independent physical, run, map and structure validation."""
from collections import defaultdict,Counter
from itertools import combinations,permutations
from core import N,lcp,legal,decode,encode
from streaming import all_records
from independent import records
from score import exceptional

def physical(k,pt,S):
 legal(k)
 inverse=[]
 for u in k['actions']:
  v=[0]*N
  for j,i in enumerate(u):v[i]=j
  inverse.append(v)
 for word,out in zip(pt,S):
  assert decode(k,out)==word and encode(k,word)==out
  D=k['deck'][:]
  for a,z in zip(word,out):
   assert D[k['read'][a]]==z
   n=[None]*N
   for i,v in enumerate(D):n[inverse[a][i]]=v
   D=n
 assert sum(map(len,pt))==sum(map(len,S))

def checks(S,H):
 assert all_records(S)==records(H)
 for h in H:
  a,b=S[h['i']],S[h['j']];ar=set(zip(a[h['start']:h['end']],b[h['other_start']:h['other_end']]))
  assert sorted(map(list,ar))==h['arrows'] and len(ar)==len({x for x,y in ar})==len({y for x,y in ar})
  assert h['literal_equalities']==sum(x==y for x,y in zip(a[h['start']:h['end']],b[h['other_start']:h['other_end']]))

def independent_structure(S,H):
 offsets=defaultdict(set);edges=defaultdict(list); maps=[]
 for idx,h in enumerate(H):
  a,b=h['i'],h['j'];m=dict(h['arrows']);maps.append(m);offsets[a,b].add(h['offset'])
  edges[a].append((b,h['start'],h['end'],h['offset'],m,idx,0))
  edges[b].append((a,h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in m.items()},idx,1))
 nc=0
 for i,j in combinations(range(len(H)),2):
  if exceptional(H[i]) and exceptional(H[j]):continue
  f,g=maps[i],maps[j]
  for x in f.keys()&g.keys():
   if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:nc+=1
 # Cycles start at their smallest node; choose one of the two directed traversals.
 count=0
 def dfs(root,node,path,shift,lo,hi,first):
  nonlocal count
  for e in edges[node]:
   nxt,s,t,d,m,idx,rev=e
   if path and (idx==path[-1][0] and rev!=path[-1][1]):continue
   lo2=max(lo,s-shift);hi2=min(hi,t-shift)
   if lo2>=hi2:continue
   if nxt==root:
    if shift+d==0 and first<(2*idx+(1-rev)):count+=1
   elif len(path)<7 and nxt>root and nxt not in {p[2] for p in path}:
    dfs(root,nxt,path+[(idx,rev,nxt)],shift+d,lo2,hi2,first)
   if count>=69:return
 for root in range(9):
  for e in edges[root]:
   nxt,s,t,d,m,idx,rev=e
   if nxt>root:dfs(root,nxt,[(idx,rev,nxt)],d,s,t,2*idx+rev)
   if count>=69:break
  if count>=69:break
 best=bad=0
 for a,b,c in permutations(range(9),3):
  for eb in edges[a]:
   if eb[0]!=b:continue
   for ec in edges[b]:
    if ec[0]!=c:continue
    for ea in edges[c]:
     if ea[0]!=a or eb[3]+ec[3]+ea[3]:continue
     lo=max(eb[1],ec[1]-eb[3],ea[1]-eb[3]-ec[3]);hi=min(eb[2],ec[2]-eb[3],ea[2]-eb[3]-ec[3])
     if lo>=hi:continue
     outcomes=[ea[4][ec[4][eb[4][x]]]==x for x in set(S[a][lo:hi])]
     bad+=outcomes.count(False)
     if all(outcomes):best=max(best,len(outcomes))
 return dict(passages=len(H),extras=sum(not exceptional(h) for h in H),max_offsets=max((len(z) for z in offsets.values()),default=0),closures=count,noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
