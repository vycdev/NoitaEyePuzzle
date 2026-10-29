"""Independent integer graph counting from canonical spans."""
from collections import defaultdict
LIMIT={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
EXCLUDE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def excluded(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in EXCLUDE

def classify(v):
 hits={k:(v[k]>=threshold and (k!='triangle_agreements' or v['triangle_failures']==0)) for k,threshold in LIMIT.items()}
 return {'hits':hits,'joint':all(hits.values())}

def evaluate(S,H):
 adj=defaultdict(list);directions=[];offsets=defaultdict(set);maps=[]
 for n,h in enumerate(H):
  f=dict(h['arrows']);maps.append(f);i,j=h['i'],h['j'];d=h['offset'];offsets[i,j].add(d)
  for e in ((i,j,h['start'],h['end'],d,f,n*2),(j,i,h['other_start'],h['other_end'],-d,{y:x for x,y in f.items()},n*2+1)):
   directions.append(e);adj[e[0]].append(e)
 nc=0
 for i,f in enumerate(maps):
  for j in range(i):
   if excluded(H[i]) and excluded(H[j]):continue
   g=maps[j]
   for x in f.keys() & g.keys():
    a=g.get(f[x]);b=f.get(g[x]);nc+=a is not None and b is not None and a!=b
 agree=fail=0
 for a,b,lo,hi,dx,f,_ in directions:
  for e in adj[b]:
   if e[1]==a:continue
   for w in adj[e[1]]:
    if w[1]!=a or dx+e[4]+w[4]!=0:continue
    left=max(lo,e[2]-dx,w[2]-dx-e[4]);right=min(hi,e[3]-dx,w[3]-dx-e[4])
    if left>=right:continue
    seq=[w[5][e[5][f[x]]]==x for x in set(S[a][left:right])]
    fail+=seq.count(False)
    if all(seq):agree=max(agree,len(seq))
 closures=0
 def walk(root,vertex,seen,offset,lo,hi,first,last,depth):
  nonlocal closures
  for e in adj[vertex]:
   if e[6]==(last^1):continue
   left=max(lo,e[2]-offset);right=min(hi,e[3]-offset)
   if left>=right:continue
   if e[1]==root:
    if 2<=depth+1<=8 and offset+e[4]==0 and first<(e[6]^1):closures+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:
    walk(root,e[1],seen|{e[1]},offset+e[4],left,right,first,e[6],depth+1)
   if closures>=69:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if closures>=69:break
  if closures>=69:break
 v={'passages':len(H),'extras':sum(not excluded(h) for h in H),'max_offsets':max((len(x) for x in offsets.values()),default=0),'closures':closures,'noncommuting':nc,'triangle_agreements':agree,'triangle_failures':fail}
 return {**v,**classify(v)}
