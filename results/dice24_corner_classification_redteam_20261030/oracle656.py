"""Slow literal equality and graph oracle, written independently of the reducer."""
import itertools,collections
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def discover(b):
 cuts=[]
 for i,a in enumerate(b):
  cuts.append(max([0]+[next((p for p,(v,w) in enumerate(zip(a,b[j])) if v!=w),min(len(a),len(b[j]))) for j in range(i)]))
 out=[]
 for i,j in itertools.combinations(range(len(b)),2):
  a,c=b[i],b[j]
  for delta in range(1-len(a),len(c)):
   low=max(cuts[i],cuts[j]-delta,0,-delta);high=min(len(a),len(c)-delta);previous=-1
   if high-low<24:continue
   for start in range(low,high):
    f={};g={};end=start;eq=0
    while end<high:
     v,w=a[end],c[end+delta]
     if (v in f and f[v]!=w) or (w in g and g[w]!=v):break
     f[v]=w;g[w]=v;eq+=v==w;end+=1
    n=end-start
    if end!=previous and n>=24 and 4*eq<=n and n-len(f)>=3:
     out.append(dict(i=i,j=j,start=start,end=end,other_start=start+delta,other_end=end+delta,offset=delta,length=n,strength=n-len(f),distinct=len(f),literal_equalities=eq,arrows=sorted([list(x) for x in f.items()])))
    previous=end
 return out
def recount(b,H):
 edges=[];adj=collections.defaultdict(list);maps=[];extra=[];offset=collections.defaultdict(set)
 for h in H:
  i,j,x,y,n=(h[k] for k in ('i','j','start','other_start','length'));m={b[i][x+p]:b[j][y+p] for p in range(n)};maps.append(m);extra.append((i,j,x,y,n) not in ANCHORS);offset[i,j].add(y-x)
  for u,v,start,shift,mp in ((i,j,x,y-x,m),(j,i,y,x-y,{w:v for v,w in m.items()})):
   e=(u,v,start,start+n,shift,mp,len(edges));edges.append(e);adj[u].append(e)
 nc=sum(1 for i,f in enumerate(maps) for j,g in enumerate(maps[:i]) if extra[i] or extra[j] for v in f if v in g and g[v] in f and f[v] in g and f[g[v]]!=g[f[v]])
 support=bad=0
 for a in edges:
  for c in adj[a[1]]:
   for d in adj[c[1]]:
    if c[1]==a[0] or d[1]!=a[0] or a[4]+c[4]+d[4]!=0:continue
    positions=[p for p in range(a[2],a[3]) if c[2]<=p+a[4]<c[3] and d[2]<=p+a[4]+c[4]<d[3]];labels={b[a[0]][p] for p in positions};wrong=sum(d[5][c[5][a[5][v]]]!=v for v in labels);bad+=wrong
    if not wrong:support=max(support,len(labels))
 count=steps=0;unknown=False
 def walk(root,path,vertices,positions,shift):
  nonlocal count,steps,unknown
  steps+=1
  if steps>20000000:unknown=True;return
  for e in adj[vertices[-1]]:
   if e[6]==(path[-1][6]^1):continue
   p=[v for v in positions if e[2]<=v+shift<e[3]]
   if not p:continue
   if e[1]==root:
    if len(path)+1<=8 and shift+e[4]==0 and path[0][6]<(e[6]^1):count+=1
   elif len(path)+1<8 and e[1]>root and e[1] not in vertices:walk(root,path+[e],vertices+[e[1]],p,shift+e[4])
   if count>=70 or unknown:return
 for root in range(len(b)):
  for e in adj[root]:
   if e[1]>root:walk(root,[e],[root,e[1]],list(range(e[2],e[3])),e[4])
   if count>=70 or unknown:break
  if count>=70 or unknown:break
 return dict(passages=len(H),extras=sum(extra),closures=count,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if count>=70 else 'EXACT',noncommuting=nc,triangle_agreements=support,triangle_failures=bad,max_offsets=max((len(s) for s in offset.values()),default=0))
def tiny_passages(a,b,minimum=3):
 result=[]
 for d in range(1-len(a),len(b)):
  lo=max(0,-d);hi=min(len(a),len(b)-d);previous=-1
  for start in range(lo,hi):
   end=start
   while end<hi:
    pairs=list(zip(a[start:end+1],b[start+d:end+d+1]));f=dict(pairs);inv={y:x for x,y in pairs}
    if any(f[x]!=y or inv[y]!=x for x,y in pairs):break
    end+=1
   if end!=previous and end-start>=minimum:result.append((start,end,d))
   previous=end
 return result
