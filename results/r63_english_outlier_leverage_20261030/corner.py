"""Independent frozen five-floor and return-count selection."""
from collections import defaultdict
from itertools import combinations
BASE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def evaluate(S,H):
 edges=[];out=defaultdict(list);noncommuting=0;standard=[]
 for i,h in enumerate(H):
  standard.append((h['i'],h['j'],h['start'],h['other_start'],h['length']) in BASE)
  f=dict(h['arrows']);g={v:k for k,v in f.items()}
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],g,2*i+1)])
 for a,b in combinations(range(len(H)),2):
  if standard[a] and standard[b]:continue
  f=dict(H[a]['arrows']);g=dict(H[b]['arrows'])
  noncommuting+=sum(f[g[x]]!=g[f[x]] for x in f.keys()&g.keys() if g[x] in f and f[x] in g)
 for edge in edges:out[edge[0]].append(edge)
 best=fail=0
 for e in edges:
  for f in out[e[1]]:
   if f[1]==e[0]:continue
   for g in out[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4]);labels=set(S[e[0]][lo:hi]) if lo<hi else set()
    bad=sum(g[5][f[5][e[5][x]]]!=x for x in labels);fail+=bad
    if not bad:best=max(best,len(labels))
 count=0
 def paths(root,here,seen,shift,lo,hi,first,last,depth):
  nonlocal count
  for e in out[here]:
   if count>=69:return
   if e[6]==(last^1):continue
   a=max(lo,e[2]-shift);b=min(hi,e[3]-shift)
   if a>=b:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):count+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:paths(root,e[1],seen|{e[1]},shift+e[4],a,b,first,e[6],depth+1)
 for root in range(len(S)):
  for e in out[root]:
   if count>=69:break
   if e[1]>root:paths(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
 hits=[0]*32;op=[0]*8
 for i,j in combinations(range(len(S)),2):
  a,b=S[i],S[j];n=min(len(a),len(b));d=0
  while d<n and a[d]==b[d]:d+=1
  if not 0<d<n:continue
  for k in range(1,min(33,n-d)):
   hits[k-1]+=a[d+k]==b[d+k]
   if k<=8:op[k-1]+=1
 joint=len(H)>=18 and len(H)-sum(standard)>=13 and count>=69 and noncommuting>=119 and best>=25 and fail==0
 doubles=sum(sum(x==y for x,y in zip(s,s[1:])) for s in S)
 corner=None if not sum(op[:4]) or not sum(op[4:]) else bool(joint and not doubles and 45<=sum(hits)<=95 and 144*sum(hits[:4])<=6*sum(op[:4]) and 144*sum(hits[4:8])>=8*sum(op[4:]))
 return {'corner':corner,'joint':joint,'passages':len(H),'extras':len(H)-sum(standard),'closures':count,'noncommuting':noncommuting,'triangle_agreements':best,'triangle_failures':fail,'S2':sum(hits),'doubles':doubles,'opportunities_1_8':op}
