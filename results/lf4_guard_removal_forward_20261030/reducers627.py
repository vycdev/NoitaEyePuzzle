"""Reducers independently implemented from declared lag and graph definitions."""
from itertools import combinations
from collections import defaultdict
OPEN={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def score(p):
 S=p['S']; H=p['H']; counts=[0]*64; opportunities=[0]*64; first=[0]*64; at_risk=[0]*64; prefixes=[]
 for a,b in combinations(S,2):
  end=min(len(a),len(b)); start=next((i for i in range(end) if a[i]!=b[i]),end); prefixes.append(start)
  if start==0 or start==end:continue
  alive=True
  for lag in range(1,65):
   if start+lag>=end:break
   i=lag-1;opportunities[i]+=1;at_risk[i]+=alive
   if a[start+lag]==b[start+lag]:
    counts[i]+=1
    if alive:first[i]+=1;alive=False
 maps=[dict(h['arrows']) for h in H]; nc=0
 for i,j in combinations(range(len(H)),2):
  h,g=H[i],H[j]
  if all((z['i'],z['j'],z['start'],z['other_start'],z['length']) in OPEN for z in (h,g)):continue
  x,y=maps[i],maps[j]
  nc+=sum(x[y[v]]!=y[x[v]] for v in x.keys()&y.keys() if y[v] in x and x[v] in y)
 edges=[];offsets=defaultdict(set)
 for i,h in enumerate(H):
  x=maps[i]; offsets[(h['i'],h['j'])].add(h['offset'])
  edges.append((h['i'],h['j'],h['start'],h['end'],h['offset'],x,2*i))
  edges.append((h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in x.items()},2*i+1))
 adj=defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 best=bad=0
 for e in edges:
  for f in adj[e[1]]:
   if f[1]==e[0]:continue
   for g in adj[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if lo>=hi:continue
    vals=set(S[e[0]][lo:hi]); errors=sum(g[5][f[5][e[5][v]]]!=v for v in vals);bad+=errors
    if not errors:best=max(best,len(vals))
 # Count oriented, canonical simple cycles of length <=8; 69 certificates suffice.
 closures=0
 for root in range(9):
  stack=[]
  for e in reversed(adj[root]):
   if e[1]>root:stack.append((e[1],frozenset((root,e[1])),e[4],e[2],e[3],e[6],e[6],1))
  while stack and closures<69:
   at,seen,delta,lo,hi,first_edge,last,depth=stack.pop()
   for e in adj[at]:
    if e[6]==(last^1):continue
    l=max(lo,e[2]-delta);u=min(hi,e[3]-delta)
    if l>=u:continue
    if e[1]==root:
     if depth+1<=8 and delta+e[4]==0 and first_edge<(e[6]^1):closures+=1
    elif depth+1<8 and e[1]>root and e[1] not in seen:stack.append((e[1],seen|{e[1]},delta+e[4],l,u,first_edge,e[6],depth+1))
    if closures>=69:break
  if closures>=69:break
 doubles=sum(sum(x==y for x,y in zip(body,body[1:])) for body in S)
 bins=[(0,4),(4,8),(8,16),(16,32),(32,64)]
 h=[sum(counts[a:b]) for a,b in bins];o=[sum(opportunities[a:b]) for a,b in bins]
 values={'passages':len(H),'extras':sum((z['i'],z['j'],z['start'],z['other_start'],z['length']) not in OPEN for z in H),'closures':closures,'noncommuting':nc,'triangle':best,'conflicts':bad,'offset':max((len(x) for x in offsets.values()),default=0)}
 hits={k:values[k]>=v for k,v in {'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle':25,'offset':4}.items()};hits['triangle']=hits['triangle'] and bad==0
 joint=all(hits[x] for x in ('passages','extras','closures','noncommuting','triangle'))
 s2=sum(counts[:32]);corner=joint and 45<=s2<=95 and h[0]*144<=6*o[0] and h[1]*144>=8*o[1] and o[0]>0 and o[1]>0
 return {**values,'hits':hits,'structural_joint':joint,'legal_joint':joint and doubles==0,'historical_joint':joint and hits['offset'],'structural_corner':corner,'legal_corner':corner and doubles==0,'doubles':doubles,'S2':s2,'E8':sum(counts[:8])/s2 if s2 else None,'lag_counts':counts,'opportunities':opportunities,'first_counts':first,'risk_counts':at_risk,'bins_hits':h,'bins_opportunities':o,'prefix_lengths':prefixes,'guards':p['guards'],'selected_guards':p['selected_guards'],'trial':p['trial'],'arm':p['arm'],'language':p['language'],'book':p['book']}
