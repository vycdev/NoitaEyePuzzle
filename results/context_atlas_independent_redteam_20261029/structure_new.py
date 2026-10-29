"""Independent equality-window and graph certificate reconstruction."""
from collections import defaultdict
from itertools import combinations
from time import monotonic
EXPECTED={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
FLOORS={'passages':18,'extras':13,'offsets':4,'closures':69,'noncommuting':119,'triangles':25}

def prefix(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))

def passages(seq):
 cuts=[max((prefix(seq[i],s) for s in seq[:i]),default=0) for i in range(len(seq))]
 out=[]
 for i,j in combinations(range(len(seq)),2):
  a,b=seq[i],seq[j]
  for offset in range(1-len(a),len(b)):
   low=max(cuts[i],cuts[j]-offset,0,-offset);high=min(len(a),len(b)-offset)
   if high-low<24:continue
   # Two-sided maximal windows: independently restart at each left endpoint,
   # suppress endpoints whose right edge has already been emitted or rejected.
   last=-1
   for left in range(low,high-23):
    forward={};reverse={};literal=0;right=left
    while right<high:
     x,y=a[right],b[right+offset]
     if (x in forward and forward[x]!=y) or (y in reverse and reverse[y]!=x):break
     forward[x]=y;reverse[y]=x;literal+=x==y;right+=1
    length=right-left
    if right>last and length>=24 and 4*literal<=length and length-len(forward)>=3:
     out.append({'i':i,'j':j,'start':left,'end':right,'other_start':left+offset,'other_end':right+offset,'offset':offset,'length':length,'arrows':sorted(forward.items())})
    last=right
 return cuts,out

def exact(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in EXPECTED

def check_witness(seq,h):
 x=seq[h['i']][h['start']:h['end']];y=seq[h['j']][h['other_start']:h['other_end']]
 assert len(x)==len(y)==h['length'] and h['other_start']-h['start']==h['offset']
 f={};rev={}
 for a,b in zip(x,y):
  assert a not in f or f[a]==b
  assert b not in rev or rev[b]==a
  f[a]=b;rev[b]=a
 assert sorted(f.items())==h['arrows'] and len(x)>=24 and 4*sum(a==b for a,b in zip(x,y))<=len(x) and len(x)-len(f)>=3
 return len(x)

def directed(H):
 out=[]
 for k,h in enumerate(H):
  f=dict(h['arrows']);r={v:a for a,v in f.items()}
  out.append((h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*k))
  out.append((h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],r,2*k+1))
 return out

def graph(seq,H,cap=10):
 offsets=defaultdict(set)
 for h in H:offsets[h['i'],h['j']].add(h['offset'])
 maps=[dict(h['arrows']) for h in H];nc=0;opp=0
 for i,f in enumerate(maps):
  for j,g in enumerate(maps[:i]):
   if exact(H[i]) and exact(H[j]):continue
   for a in f.keys() & g.keys():
    if f[a] in g and g[a] in f:opp+=1;nc+=g[f[a]]!=f[g[a]]
 es=directed(H);adj=defaultdict(list)
 for e in es:adj[e[0]].append(e)
 best=bad=0;triangle=None
 for e in es:
  a,b,lo,hi,d,f,c=e
  for z in adj[b]:
   if z[1]==a:continue
   left=max(lo,z[2]-d);right=min(hi,z[3]-d)
   if left>=right:continue
   for w in adj[z[1]]:
    if w[1]!=a or d+z[4]+w[4]:continue
    l=max(left,w[2]-d-z[4]);r=min(right,w[3]-d-z[4])
    if l>=r:continue
    agree=fail=0
    for x in set(seq[a][l:r]):
     y=f[x];t=z[5][y];q=w[5][t];agree+=q==x;fail+=q!=x
    bad+=fail
    if not fail and agree>best:best=agree;triangle={'codes':[c,z[6],w[6]],'overlap':[l,r]}
 start=monotonic();cycles=[];timeout=False;nodes=0
 def dfs(root,at,seen,shift,lo,hi,path):
  nonlocal timeout,nodes
  nodes+=1
  if nodes%512==0 and monotonic()-start>=cap:timeout=True;return
  for e in adj[at]:
   if e[6]==(path[-1]^1):continue
   l=max(lo,e[2]-shift);r=min(hi,e[3]-shift)
   if l>=r:continue
   off=shift+e[4];n=len(path)+1
   if e[1]==root:
    if 2<=n<=8 and off==0 and path[0]<(e[6]^1):
     cycles.append({'codes':path+[e[6]],'overlap':[l,r]})
     if len(cycles)>=69:return
   elif n<8 and e[1]>root and e[1] not in seen:
    dfs(root,e[1],seen|{e[1]},off,l,r,path+[e[6]])
   if timeout or len(cycles)>=69:return
 for root in range(len(seq)):
  for e in adj[root]:
   if e[1]<=root:continue
   dfs(root,e[1],{root,e[1]},e[4],e[2],e[3],[e[6]])
   if timeout or len(cycles)>=69:break
  if timeout or len(cycles)>=69:break
 status='AT_LEAST' if len(cycles)>=69 else 'UNKNOWN' if timeout else 'EXACT'
 result={'passages':len(H),'extras':sum(not exact(h) for h in H),'offsets':max((len(x) for x in offsets.values()),default=0),'closures':len(cycles),'closure_status':status,'noncommuting':nc,'noncommuting_opportunities':opp,'triangles':best,'triangle_failures':bad,'triangle_witness':triangle,'closure_witnesses':cycles,'closure_nodes':nodes}
 result['hits']={k:(None if k=='closures' and status=='UNKNOWN' and len(cycles)<69 else result[k]>=v) for k,v in FLOORS.items()}
 result['hits']['triangles']=result['hits']['triangles'] and bad==0
 result['joint']=False if False in result['hits'].values() else None if None in result['hits'].values() else True
 return result

def verify_cycles(H,cycles):
 es=directed(H); seen=set()
 for w in cycles:
  codes=w['codes'];edges=[es[i] for i in codes];assert 2<=len(codes)<=8
  assert len(set(e[0] for e in edges))==len(edges) and all(edges[i][1]==edges[(i+1)%len(edges)][0] for i in range(len(edges)))
  assert edges[0][0]==min(e[0] for e in edges) and codes[0]<(codes[-1]^1) and sum(e[4] for e in edges)==0
  shift=0;low=-10**9;high=10**9
  for e in edges:low=max(low,e[2]-shift);high=min(high,e[3]-shift);shift+=e[4]
  assert [low,high]==w['overlap'] and low<high and tuple(codes) not in seen
  seen.add(tuple(codes))

def verify_triangle(seq,H,witness,expected):
 if witness is None:
  assert expected==0;return
 es=directed(H);a,b,c=[es[k] for k in witness['codes']];l,r=witness['overlap']
 assert a[1]==b[0] and b[1]==c[0] and c[1]==a[0] and len({a[0],b[0],c[0]})==3
 assert a[4]+b[4]+c[4]==0
 assert l==max(a[2],b[2]-a[4],c[2]-a[4]-b[4]) and r==min(a[3],b[3]-a[4],c[3]-a[4]-b[4]) and l<r
 labels=set(seq[a[0]][l:r]);assert len(labels)==expected
 assert all(c[5][b[5][a[5][x]]]==x for x in labels)
