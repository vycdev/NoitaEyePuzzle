"""Independent traversal and per-lag recount; uses saved passage certificates."""
from collections import defaultdict
from itertools import combinations
SPECIAL={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def recount(p):
 s=p['S'];H=p['H'];counts=[];opps=[];first=[];risk=[]
 for d in range(1,65):
  hit=op=firsthit=atrisk=0
  for i,j in combinations(range(9),2):
   a,b=s[i],s[j];m=min(len(a),len(b));k=next((t for t in range(m) if a[t]!=b[t]),m)
   if k==0 or k+d>=m:continue
   op+=1;hit+=a[k+d]==b[k+d];alive=all(a[k+u]!=b[k+u] for u in range(1,d));atrisk+=alive;firsthit+=alive and a[k+d]==b[k+d]
  counts.append(hit);opps.append(op);first.append(firsthit);risk.append(atrisk)
 maps=[dict(h['arrows']) for h in H];nc=0
 for i,j in combinations(range(len(H)),2):
  h1,h2=H[i],H[j]
  if all((h['i'],h['j'],h['start'],h['other_start'],h['length']) in SPECIAL for h in (h1,h2)):continue
  f,g=maps[i],maps[j]
  for x in range(83):
   if x in f and x in g and f[x] in g and g[x] in f and f[g[x]]!=g[f[x]]:nc+=1
 adj=defaultdict(list);offsets=defaultdict(set);edges=[]
 for i,h in enumerate(H):
  f=maps[i];offsets[(h['i'],h['j'])].add(h['offset'])
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)])
 for e in edges:adj[e[0]].append(e)
 best=conflicts=0
 for e in edges:
  for f in adj[e[1]]:
   for g in adj[f[1]]:
    if f[1]==e[0] or g[1]!=e[0] or e[4]+f[4]+g[4]:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if lo>=hi:continue
    domain=set(s[e[0]][lo:hi]);wrong=sum(g[5][f[5][e[5][x]]]!=x for x in domain);conflicts+=wrong
    if wrong==0:best=max(best,len(domain))
 cycles=0
 def visit(root,at,seen,delta,lo,hi,initial,last,depth):
  nonlocal cycles
  for e in adj[at]:
   if e[6]==(last^1):continue
   l=max(lo,e[2]-delta);u=min(hi,e[3]-delta)
   if l>=u:continue
   if e[1]==root:
    if depth+1<=8 and delta+e[4]==0 and initial<(e[6]^1):cycles+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:visit(root,e[1],seen|{e[1]},delta+e[4],l,u,initial,e[6],depth+1)
   if cycles>=69:return
 for root in range(9):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if cycles>=69:break
  if cycles>=69:break
 return {'lag_counts':counts,'opportunities':opps,'first_counts':first,'risk_counts':risk,'passages':len(H),'extras':sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in SPECIAL for h in H),'closures':cycles,'noncommuting':nc,'triangle':best,'conflicts':conflicts,'offset':max((len(x) for x in offsets.values()),default=0)}
