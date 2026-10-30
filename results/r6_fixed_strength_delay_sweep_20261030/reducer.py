"""Step 654 independent iterative graph and raw-lag reducer.
Graph algorithm adapted from 632's independent audit611, not producer counters.
"""
import collections,itertools
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
BINS=((0,4),(4,8),(8,16),(16,32),(32,64))
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def lags(S):
 hits=[0]*64;op=[0]*64
 for a,b in itertools.combinations(S,2):
  d=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if not 0<d<min(len(a),len(b)):continue
  for t in range(d+1,min(len(a),len(b),d+65)):
   j=t-d-1;op[j]+=1;hits[j]+=a[t]==b[t]
 return hits,op
def graph(S,H,cap=20000000):
 isae=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
 maps=[dict(h['arrows']) for h in H];nc=0;offsets=collections.defaultdict(set);edges=[]
 for i,h in enumerate(H):
  f=maps[i];offsets[h['i'],h['j']].add(h['offset'])
  for j in range(i):
   if isae(h) and isae(H[j]):continue
   g=maps[j]
   for x in f.keys() & g.keys():
    if g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{y:x for x,y in f.items()},2*i+1)])
 adj=collections.defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 best=bad=0
 for a,b,s,t,d,f,code in edges:
  for z in adj[b]:
   if z[1]==a:continue
   for q in adj[z[1]]:
    if q[1]!=a or d+z[4]+q[4]:continue
    left=max(s,z[2]-d,q[2]-d-z[4]);right=min(t,z[3]-d,q[3]-d-z[4]);labels=set(S[a][left:right]) if left<right else set()
    failures=sum(q[5][z[5][f[x]]]!=x for x in labels);bad+=failures
    if not failures:best=max(best,len(labels))
 closures=nodes=0;capped=False
 for root in range(len(S)):
  stack=[]
  for e in reversed(adj[root]):
   if e[1]>root:stack.append((e[1],frozenset((root,e[1])),e[4],e[2],e[3],e[6],e[6],1))
  while stack and closures<69:
   at,seen,d,lo,hi,first,last,depth=stack.pop();nodes+=1
   if nodes>cap:capped=True;break
   more=[]
   for e in adj[at]:
    if e[6]==(last^1):continue
    left=max(lo,e[2]-d);right=min(hi,e[3]-d)
    if left>=right:continue
    if e[1]==root:
     if depth+1<=8 and d+e[4]==0 and first<(e[6]^1):closures+=1
     if closures>=69:break
    elif depth+1<8 and e[1]>root and e[1] not in seen:more.append((e[1],seen|{e[1]},d+e[4],left,right,first,e[6],depth+1))
   stack.extend(reversed(more))
  if capped or closures>=69:break
 r={'passages':len(H),'extras':sum(not isae(h) for h in H),'max_offsets':max(map(len,offsets.values()),default=0),'closures':closures,'closure_status':'UNKNOWN' if capped else 'AT_LEAST' if closures>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad}
 r['hits']={f:r[f]>=v and not(f=='closures' and capped) and not(f=='triangle_agreements' and bad) for f,v in FLOORS.items()};r['joint']=all(r['hits'].values());return r
def score(p):
 S=p['S'];r=graph(S,p['H']);h,o=lags(S);r.update(id=p['id'],trial=p['trial'],language=p['language'],book=p['book'],lag_counts=h,opportunities=o,S2=sum(h[:32]),doubles=sum(x==y for s in S for x,y in zip(s,s[1:])))
 r['E8']=sum(h[:8])/r['S2'] if r['S2'] else None
 for name,(a,b) in zip(('1_4','5_8','9_16','17_32','33_64'),BINS):r['occupancy_'+name]=sum(h[a:b])/sum(o[a:b]) if sum(o[a:b]) else None
 e,l=r['occupancy_1_4'],r['occupancy_5_8'];r['corner']=bool(r['joint'] and not r['doubles'] and 45<=r['S2']<=95 and e is not None and l is not None and e<=6/144 and l>=8/144)
 return r
