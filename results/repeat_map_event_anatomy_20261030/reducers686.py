"""Independent passage graph, return, and floor reducers for step 686."""
import collections,itertools
L=(98,102,117,101,136,123,118,119,113)
OFF=tuple(sum(L[:i]) for i in range(9)); N=sum(L)
EXCLUDED={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def graph(H):
 edges=set()
 for h in H:
  i,j=h['i'],h['j'];s,t=h['start'],h['other_start'];n=h['length']
  assert 0<=i<j<9 and s>=0 and t>=0 and s+n<=L[i] and t+n<=L[j] and h['end']==s+n and h['other_end']==t+n
  edges.update((OFF[i]+s+k,OFF[j]+t+k) for k in range(n))
 parents={};sizes={};adjacency=collections.defaultdict(list)
 def root(i):
  while parents[i]!=i:
   parents[i]=parents[parents[i]];i=parents[i]
  return i
 for a,b in edges:
  if a not in parents:parents[a]=a;sizes[a]=1
  if b not in parents:parents[b]=b;sizes[b]=1
  adjacency[a].append(b);adjacency[b].append(a)
  x,y=root(a),root(b)
  if x!=y:
   if sizes[x]<sizes[y]:x,y=y,x
   parents[y]=x;sizes[x]+=sizes[y]
 groups=collections.Counter(root(i) for i in parents);u=sorted(groups.values())
 seen=set();v=[]
 for i in adjacency:
  if i in seen:continue
  queue=[i];seen.add(i);n=0
  while queue:
   x=queue.pop();n+=1
   for y in adjacency[x]:
    if y not in seen:seen.add(y);queue.append(y)
  v.append(n)
 assert u==sorted(v) and sum(u)<=N
 z=[n for n in u if n>1];return {'R':sum(z),'J':len(z),'M':sum(n-1 for n in z)}

def returns(S):
 hits=[0]*64;opp=[0]*64;opening=[];runs=[];hits2=[0]*64;opp2=[0]*64;runs2=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j];n=min(len(a),len(b));d=next((k for k in range(n) if a[k]!=b[k]),n);opening.append([i,j,d])
  if d==0 or d==n:continue
  flags=[]
  for lag in range(1,min(64,n-d-1)+1):
   x=a[d+lag]==b[d+lag];hits[lag-1]+=x;opp[lag-1]+=1;flags.append(x)
  for hit,g in itertools.groupby(enumerate(flags),lambda q:q[1]):
   span=list(g)
   if hit:runs.append({'pair':[i,j],'start':d+1+span[0][0],'end':d+1+span[-1][0],'lag_start':span[0][0]+1,'lag_end':span[-1][0]+1,'length':len(span),'first_mismatch':d})
  x=0
  for pos in range(d+1,min(n,d+65)):
   k=pos-d-1;opp2[k]+=1
   if a[pos]==b[pos]:
    hits2[k]+=1
    if x==0:start=pos
    x+=1
   elif x:
    runs2.append((i,j,start,pos-1,x));x=0
  if x:runs2.append((i,j,start,min(n,d+65)-1,x))
 assert hits==hits2 and opp==opp2 and [(r['pair'][0],r['pair'][1],r['start'],r['end'],r['length']) for r in runs]==runs2
 e8n=sum(hits[:8]);s2=sum(hits[:32]);a=sum(hits[:4]);b=sum(hits[4:8]);ao=sum(opp[:4]);bo=sum(opp[4:8]);mx=max((r['length'] for r in runs),default=0)
 return {'hits':hits,'opportunities':opp,'S2':s2,'E8_numerator':e8n,'E8_denominator':s2,'E8':e8n/s2 if s2 else None,'early_hits':a,'early_opportunities':ao,'next_hits':b,'next_opportunities':bo,'early_occupancy':a/ao if ao else None,'next_occupancy':b/bo if bo else None,'occupancy_difference':b/bo-a/ao if ao and bo else None,'Lmax':mx,'maximal_runs':runs,'shared_openings':opening}
def floors(S,H):
 def excluded(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in EXCLUDED
 maps=[dict(h['arrows']) for h in H];nc=0;edges=[]
 for idx,h in enumerate(H):
  f=maps[idx]
  for k in range(idx):
   if excluded(h) and excluded(H[k]):continue
   g=maps[k]
   for x in f.keys() & g.keys():
    if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:nc+=1
  i,j=h['i'],h['j'];d=h['offset']
  edges.append((i,j,h['start'],h['end'],d,f,idx*2));edges.append((j,i,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()},idx*2+1))
 adj=[[] for _ in range(9)]
 for e in edges:adj[e[0]].append(e)
 best=0;bad=0
 for a,b,s,t,d,f,_ in edges:
  for _,c,u,v,e,g,_ in adj[b]:
   if c==a:continue
   for _,z,w,x,h,q,_ in adj[c]:
    if z!=a or d+e+h:continue
    lo=max(s,u-d,w-d-e);hi=min(t,v-d,x-d-e)
    if lo>=hi:continue
    labels=set(S[a][lo:hi]);fails=sum(q[g[f[y]]]!=y for y in labels);bad+=fails
    if not fails:best=max(best,len(labels))
 closures=0
 for origin in range(9):
  stack=[(e[1],{origin,e[1]},e[4],e[2],e[3],e[6],e[6],1) for e in reversed(adj[origin]) if e[1]>origin]
  while stack and closures<69:
   node,visited,offset,lo,hi,first,last,depth=stack.pop()
   next_states=[]
   for e in adj[node]:
    if e[6]==(last^1):continue
    l=max(lo,e[2]-offset);r=min(hi,e[3]-offset)
    if l>=r:continue
    if e[1]==origin:
     if depth+1<=8 and offset+e[4]==0 and first<(e[6]^1):closures+=1
     if closures>=69:break
    elif depth+1<8 and e[1]>origin and e[1] not in visited:next_states.append((e[1],visited|{e[1]},offset+e[4],l,r,first,e[6],depth+1))
   stack.extend(reversed(next_states))
  if closures>=69:break
 vals={'passages':len(H),'extras':sum(not excluded(h) for h in H),'closures':closures,'noncommuting':nc,'triangle_agreements':best}
 vals['closure_status']='AT_LEAST' if closures>=69 else 'EXACT';vals['triangle_failures']=bad
 return vals
def select(f,r,g):
 bounds={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
 known=f['closure_status'] in ('AT_LEAST','EXACT') and not f['triangle_failures']
 return known and all(f[x]>=n for x,n in bounds.items()) and 45<=r['S2']<=95 and r['early_opportunities']>0 and r['next_opportunities']>0 and 144*r['early_hits']<=6*r['early_opportunities'] and 144*r['next_hits']>=8*r['next_opportunities']
def reduce(p):
 g=graph(p['H']);r=returns(p['S']);f=floors(p['S'],p['H']);corner=select(f,r,g)
 return {'trial':p['trial'],'arm':p['id'],'language':p['language'],'book':p['book']['id'],**g,**r,**f,'C':corner,'E':corner and g['R']>=363 and g['J']>=111 and g['M']>=252}
def compact(p):
 r=reduce(p)
 for field,n in (('passages',18),('extras',13),('closures',69),('noncommuting',119),('triangle_agreements',25)):r[('triangle_margin' if field=='triangle_agreements' else field+'_margin')]=r[field]-n
 return r
