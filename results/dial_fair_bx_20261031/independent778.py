"""Written before consulting 775 source/reducer/validator; new structural counters.

Definitions consulted: 772 note, 759 note/source and permitted751 discovery/algebra
definition. Does not import a historical detector, reducer, graph or encoder.
"""
import collections, ctypes as C, hashlib, itertools, json, pathlib
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
L=[98,102,117,101,136,123,118,119,113]; OFF=[0,98,200,317,418,554,677,795,914]
def read(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):
 with open(p) as f:
  for line in f:yield json.loads(line)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def merged(windows):
 bins=collections.defaultdict(list)
 for i,j,d,s,e in windows:bins[i,j,d].append((s,e))
 answer=[]
 for (i,j,d),v in sorted(bins.items()):
  spans=[]
  for s,e in sorted(v):
   if spans and s<=spans[-1][1]:spans[-1][1]=max(e,spans[-1][1])
   else:spans.append([s,e])
  answer.extend((i,j,d,s,e) for s,e in spans)
 return answer
WINDOWS=merged((p['i'],p['j'],p['offset'],p['start'],p['end'])for p in read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages'])
def additions(back=3):
 return [(OFF[i]+s-k,OFF[j]+s+d-k)for i,j,d,s,e in WINDOWS if (i,j,d,s,e)!=(7,8,-2,67,102)for k in range(1,back+1)]
def check_source(s):
 flat=sum(s['pt'],[])
 for p in read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']:
  for t in range(p['start'],p['end']):assert flat[OFF[p['i']]+t]==flat[OFF[p['j']]+t+p['offset']]
 if s.get('back',0):
  for a,b in additions(s['back']):assert flat[a]==flat[b],(a,b)
 for i,j in itertools.combinations(range(9),2):
  a,b=s['pt'][i],s['pt'][j];f=next((t for t,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
  assert all(a[t:t+24]!=b[t:t+24]for t in range(f+1,min(len(a),len(b))-23)),(i,j,f)
 return True
def components(windows):
 adj=collections.defaultdict(set)
 for i,j,d,s,e in windows:
  for t in range(s,e):
   a,b=OFF[i]+t,OFF[j]+t+d;adj[a].add(b);adj[b].add(a)
 seen=set();groups=[]
 for start in sorted(adj):
  if start in seen:continue
  pending=[start];seen.add(start);v=[]
  while pending:
   x=pending.pop();v.append(x)
   for y in adj[x]:
    if y not in seen:seen.add(y);pending.append(y)
  groups.append(sorted(v))
 return groups
def cycles(windows,limit=None):
 # Explicit stack of simple BODY paths; canonical orientation counts parallel edges.
 edges=[];adj=collections.defaultdict(list)
 for k,(i,j,d,s,e)in enumerate(windows):
  edges.extend([(i,j,d,s,e,2*k),(j,i,-d,s+d,e+d,2*k+1)])
 for e in edges:adj[e[0]].append(e)
 total=0
 for root in range(9):
  for e in adj[root]:
   if e[1]<=root:continue
   stack=[(e[1],frozenset([root,e[1]]),e[2],e[3],e[4],e[5],e[5],1)]
   while stack:
    at,seen,offset,lo,hi,first,last,depth=stack.pop()
    for _,dest,d,s,t,code in adj[at]:
     if code==(last^1):continue
     left,right=max(lo,s-offset),min(hi,t-offset)
     if left>=right:continue
     if dest==root:
      if depth+1<=8 and offset+d==0 and first<(code^1):total+=1
     elif depth+1<8 and dest>root and dest not in seen:stack.append((dest,seen|{dest},offset+d,left,right,first,code,depth+1))
     if limit and total>=limit:return total
 return total
def raw_returns(seq):
 lag=[0]*64
 for a,b in itertools.combinations(seq,2):
  fork=next(t for t,(x,y)in enumerate(zip(a,b))if x!=y)
  for g in range(1,min(65,min(len(a),len(b))-fork)):
   lag[g-1]+=a[fork+g]==b[fork+g]
 return dict(lag=lag,S2=sum(lag[:32]),bins=[sum(lag[a:b])for a,b in[(0,4),(4,8),(8,16),(16,32),(32,64)]])
def discover(seq):
 # Native independent sliding equality-pattern detector; JSON-neutral C ABI.
 lib=C.CDLL(str(G/'independent778.dylib'));buf=(C.c_int*(4096*6))();v=(C.c_int*1027)(*sum(seq,[]))
 n=lib.pattern778(v,buf);assert 0<=n<4096
 return [tuple(buf[k*6:(k+1)*6])for k in range(n)]
def measure(seq):
 hs=discover(seq);wins=[(i,j,d,s,e)for i,j,d,s,e,_ in hs];mw=merged(wins);groups=components(wins);sizes=sorted(map(len,groups));hist=dict(collections.Counter(sizes))
 maps=[];extras=[];special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 for i,j,d,s,e,_ in hs:
  maps.append(dict(zip(seq[i][s:e],seq[j][s+d:e+d])));extras.append((i,j,s,s+d,e-s)not in special)
 nc=0
 for x,y in itertools.combinations(range(len(hs)),2):
  if not(extras[x]or extras[y]):continue
  f,g=maps[x],maps[y]
  for a in f.keys()&g.keys():
   if g[a]in f and f[a]in g:nc+=f[g[a]]!=g[f[a]]
 directed=[]
 for h,m in zip(hs,maps):
  i,j,d,s,e,_=h;directed.extend([(i,j,d,s,e,m),(j,i,-d,s+d,e+d,{v:k for k,v in m.items()})])
 tri=bad=0
 for a,b,c in itertools.permutations(range(9),3):
  for e in [x for x in directed if x[:2]==(a,b)]:
   for f in [x for x in directed if x[:2]==(b,c)]:
    for g in [x for x in directed if x[:2]==(c,a)and x[2]+e[2]+f[2]==0]:
     lo=max(e[3],f[3]-e[2],g[3]-e[2]-f[2]);hi=min(e[4],f[4]-e[2],g[4]-e[2]-f[2])
     if lo>=hi:continue
     yes=no=0
     for z in set(seq[a][lo:hi]):
      ok=g[5][f[5][e[5][z]]]==z;yes+=ok;no+=not ok
     bad+=no
     if not no:tri=max(tri,yes)
 r=dict(R=sum(sizes),J=len(sizes),graph_M=sum(sizes)-len(sizes),M=len(mw),merged_windows=len(mw),closures_m=cycles(mw),component_sizes=sizes,largest=max(sizes,default=1),n5=hist.get(5,0),doubles=sum(x==y for body in seq for x,y in zip(body,body[1:])),noncommuting=nc,triangle_agreements=tri,triangle_failures=bad,passages=len(hs),extras=sum(extras),closures=cycles(wins,69),windows=wins,merged=mw)
 r.update(raw_returns(seq));return r
def encode(key,plain):
 # Tracks the map from original deck positions to current positions, rather than
 # updating a deck. The inverse action is composed onto label locations.
 inv=[]
 for u in key['actions']+[key['S']]:
  q=[0]*83
  for i,v in enumerate(u):q[v]=i
  inv.append(q)
 loc=[0]*83
 for i,c in enumerate(key['deck']):loc[c]=i
 bysite=list(key['deck']);out=[];delay=key['d'];history=[];A=len(key['read'])
 for t,a in enumerate(plain):
  queue=([-1]*delay+history)[-delay:]if delay else[]
  site=2*((a+sum(x+1 for x in queue if x>=0))%41)if key['kind']=='RAIL'else key['read'][a]
  c=bysite[site];out.append(c)
  old=a if not delay else history[t-delay]if t>=delay else -1
  action=inv[A if old<0 else old];loc=[action[p]for p in loc]
  for label,p in enumerate(loc):bysite[p]=label
  history.append(a)
 return out
