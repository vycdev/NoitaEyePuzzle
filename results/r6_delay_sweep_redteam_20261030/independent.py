"""Independent predicates, graph paths and counters for the exposed 654 census."""
from collections import defaultdict
from itertools import combinations
from audit import lag
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
EXEMPT={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
BINS=((0,4),(4,8),(8,16),(16,32),(32,64))
NAMES=('1_4','5_8','9_16','17_32','33_64')
def graph(bodies, passages, cap=20000000):
 maps=[dict(p['arrows']) for p in passages];edges=[];adj=defaultdict(list);offs=defaultdict(set)
 def anchor(p):return tuple(p[k] for k in ('i','j','start','other_start','length'))
 for i,p in enumerate(passages):
  offs[p['i'],p['j']].add(p['offset']);f=maps[i]
  for a,b,lo,hi,delta,m,tag in ((p['i'],p['j'],p['start'],p['end'],p['offset'],f,2*i),(p['j'],p['i'],p['other_start'],p['other_end'],-p['offset'],{v:k for k,v in f.items()},2*i+1)):
   e=(a,b,lo,hi,delta,m,tag);edges.append(e);adj[a].append(e)
 nc=0
 for i,j in combinations(range(len(passages)),2):
  if anchor(passages[i]) in EXEMPT and anchor(passages[j]) in EXEMPT:continue
  a,b=maps[i],maps[j]
  nc+=sum(a[b[x]]!=b[a[x]] for x in a.keys() & b.keys() if b[x] in a and a[x] in b)
 tri=bad=0
 for e in edges:
  for f in adj[e[1]]:
   if f[1]==e[0]:continue
   for g in adj[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4]);chars=set(bodies[e[0]][lo:hi]) if hi>lo else set()
    failure=sum(g[5][f[5][e[5][x]]]!=x for x in chars);bad+=failure
    if not failure:tri=max(tri,len(chars))
 nodes=0;closed=0;capped=False
 def visit(root,edge,seen,offset,lo,hi,first,depth):
  nonlocal nodes,closed,capped
  nodes+=1
  if nodes>cap:capped=True;return
  for v in adj[edge[1]]:
   if v[6]==(edge[6]^1):continue
   a=max(lo,v[2]-offset);b=min(hi,v[3]-offset)
   if a>=b:continue
   if v[1]==root:
    if depth+1<=8 and offset+v[4]==0 and first<(v[6]^1):closed+=1
   elif depth+1<8 and v[1]>root and v[1] not in seen:visit(root,v,seen|{v[1]},offset+v[4],a,b,first,depth+1)
   if closed>=69 or capped:return
 for root in range(len(bodies)):
  for e in adj[root]:
   if e[1]>root:visit(root,e,{root,e[1]},e[4],e[2],e[3],e[6],1)
   if closed>=69 or capped:break
  if closed>=69 or capped:break
 return dict(passages=len(passages),extras=sum(anchor(p) not in EXEMPT for p in passages),max_offsets=max((len(x) for x in offs.values()),default=0),closures=closed,closure_status='UNKNOWN' if capped else 'AT_LEAST' if closed>=69 else 'EXACT',noncommuting=nc,triangle_agreements=tri,triangle_failures=bad)
def measure(p):
 row=graph(p['S'],p['H']);h,o=lag(p['S']);row.update(id=p['id'],trial=p['trial'],language=p['language'],book=p['book'],lag_counts=h,opportunities=o,S2=sum(h[:32]),doubles=sum(a==b for s in p['S'] for a,b in zip(s,s[1:])))
 row['E8']=sum(h[:8])/row['S2'] if row['S2'] else None
 for n,(a,b) in zip(NAMES,BINS):row['occupancy_'+n]=sum(h[a:b])/sum(o[a:b]) if sum(o[a:b]) else None
 row['hits']={k:row[k]>=v and not(k=='closures' and row['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and row['triangle_failures']) for k,v in FLOORS.items()}
 row['joint']=all(row['hits'].values());e=row['occupancy_1_4'];l=row['occupancy_5_8'];row['corner']=bool(row['joint'] and row['doubles']==0 and 45<=row['S2']<=95 and e is not None and l is not None and e<=6/144 and l>=8/144)
 return row
