"""Step 625 counters. Canonical H supplies passages; graph and lag are local."""
from itertools import combinations
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
OPEN={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def lag(S):
 hits=[0]*64; opportunities=[0]*64
 for x,y in combinations(S,2):
  end=min(len(x),len(y)); fork=0
  while fork<end and x[fork]==y[fork]: fork+=1
  if fork==0 or fork==end: continue
  for t in range(fork+1,min(end,fork+65)):
   j=t-fork-1; opportunities[j]+=1;hits[j]+=x[t]==y[t]
 n=sum(hits[:32]);return {'lag_counts':hits,'opportunities':opportunities,'S2':n,'E8':sum(hits[:8])/n if n else None}
def floor_flags(r):
 return {'passages':r['passages']>=18,'extras':r['extras']>=13,'closures':r['closures'] is not None and r['closures']>=69,'noncommuting':r['noncommuting']>=119,'triangle_agreements':r['triangle_agreements']>=25 and r['triangle_failures']==0,'max_offsets':r['max_offsets']>=4}
def structure(S,H):
 arcs=[];adj=[[] for _ in S]; offsets={}; mappings=[]; special=[]
 for index,h in enumerate(H):
  f=dict(h['arrows']);mappings.append(f);special.append((h['i'],h['j'],h['start'],h['other_start'],h['length']) in OPEN)
  offsets.setdefault((h['i'],h['j']),set()).add(h['offset'])
  for u,v,lo,hi,delta,m in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{b:a for a,b in f.items()})]:
   edge=(u,v,lo,hi,delta,m,len(arcs));adj[u].append(edge);arcs.append(edge)
 nc=0
 for i,j in combinations(range(len(H)),2):
  if special[i] and special[j]:continue
  f,g=mappings[i],mappings[j]
  for x in f.keys() & g.keys():
   if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:nc+=1
 best=conflicts=0
 for a in arcs:
  for b in adj[a[1]]:
   for c in adj[b[1]]:
    if b[1]==a[0] or c[1]!=a[0] or a[4]+b[4]+c[4]:continue
    lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4])
    if lo>=hi:continue
    symbols=set(S[a[0]][lo:hi]);bad=sum(c[5][b[5][a[5][x]]]!=x for x in symbols);conflicts+=bad
    if bad==0:best=max(best,len(symbols))
 count=0
 def visit(root,node,seen,offset,lo,hi,first,previous,depth):
  nonlocal count
  for e in adj[node]:
   if count>=69:return
   if e[6]==(previous^1):continue
   left=max(lo,e[2]-offset);right=min(hi,e[3]-offset)
   if left>=right:continue
   if e[1]==root:
    if depth+1<=8 and offset+e[4]==0 and first<(e[6]^1):count+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:visit(root,e[1],seen|{e[1]},offset+e[4],left,right,first,e[6],depth+1)
 for root in range(len(S)):
  for e in adj[root]:
   if count>=69:break
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
  if count>=69:break
 r={'passages':len(H),'extras':sum(not v for v in special),'closures':count,'noncommuting':nc,'triangle_agreements':best,'triangle_failures':conflicts,'max_offsets':max(map(len,offsets.values()),default=0)}
 r['hits']=floor_flags(r);r['five_joint']=all(v for k,v in r['hits'].items() if k!='max_offsets');r['six_joint']=all(r['hits'].values());return r
