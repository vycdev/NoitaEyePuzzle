"""Reducers written for step 607; H is canonical passage discovery only."""
from itertools import combinations
from collections import defaultdict
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
OPEN={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def lag(S):
 hits=[0]*64; opportunities=[0]*64
 for a,b in combinations(S,2):
  end=min(len(a),len(b));d=next((i for i in range(end) if a[i]!=b[i]),end)
  if d==0 or d==end:continue
  for t in range(1,min(65,end-d)):
   opportunities[t-1]+=1;hits[t-1]+=int(a[d+t]==b[d+t])
 s=sum(hits[:32]);return dict(lag_counts=hits,opportunities=opportunities,S2=s,E8=sum(hits[:8])/s if s else None)
def floor_flags(r):
 return {'passages':r['passages']>=18,'extras':r['extras']>=13,'closures':r['closures'] is not None and r['closures']>=69,'noncommuting':r['noncommuting']>=119,'triangle_agreements':r['triangle_agreements']>=25 and r['triangle_failures']==0,'max_offsets':r['max_offsets']>=4}
def structure(S,H):
 maps=[dict(h['arrows']) for h in H];special=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) in OPEN for h in H]
 noncomm=0
 for i,j in combinations(range(len(H)),2):
  if special[i] and special[j]:continue
  f,g=maps[i],maps[j]
  for v in f.keys() & g.keys():
   if g[v] in f and f[v] in g and f[g[v]]!=g[f[v]]:noncomm+=1
 edges=[];by=defaultdict(list);offsets=defaultdict(set)
 for h,f in zip(H,maps):
  i=len(edges);offsets[h['i'],h['j']].add(h['offset']);e=(h['i'],h['j'],h['start'],h['end'],h['offset'],f,i);rev=(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},i+1)
  edges.extend([e,rev]);by[e[0]].append(e);by[rev[0]].append(rev)
 best=bad=0
 for e in edges:
  for f in by[e[1]]:
   for g in by[f[1]]:
    if f[1]==e[0] or g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if lo>=hi:continue
    symbols=set(S[e[0]][lo:hi]);err=sum(g[5][f[5][e[5][x]]]!=x for x in symbols);bad+=err
    if not err:best=max(best,len(symbols))
 count=0
 def walk(root,node,seen,delta,lo,hi,first,last,depth):
  nonlocal count
  for e in by[node]:
   if e[6]==(last^1):continue
   l=max(lo,e[2]-delta);h=min(hi,e[3]-delta)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and delta+e[4]==0 and first<(e[6]^1):count+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:walk(root,e[1],seen|{e[1]},delta+e[4],l,h,first,e[6],depth+1)
   if count>=69:return
 for root in range(9):
  for e in by[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if count>=69:break
  if count>=69:break
 r=dict(passages=len(H),extras=sum(not x for x in special),max_offsets=max((len(x) for x in offsets.values()),default=0),closures=count,noncommuting=noncomm,triangle_agreements=best,triangle_failures=bad)
 r['hits']=floor_flags(r);r['five_joint']=all(r['hits'][x] for x in r['hits'] if x!='max_offsets');r['six_joint']=all(r['hits'].values());return r
