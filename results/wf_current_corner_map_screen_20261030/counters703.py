"""Independent passage-coordinate and post-fork counters; no historical reducers."""
import collections,itertools
L=(98,102,117,101,136,123,118,119,113)
MASK='1'*24+'0'*4+'1'*4+'0'*4+'1'*13

def graph(H,method='uf'):
 edges=set()
 for h in H:
  for k in range(h['length']):edges.add(((h['i'],h['start']+k),(h['j'],h['other_start']+k)))
 if method=='uf':
  p={x:x for e in edges for x in e}
  def find(x):
   while p[x]!=x:x=p[x]
   return x
  for a,b in edges:p[find(a)]=find(b)
  sizes=collections.Counter(find(x) for x in p).values()
 else:
  adj=collections.defaultdict(set)
  for a,b in edges:adj[a].add(b);adj[b].add(a)
  seen=set();sizes=[]
  for x in adj:
   if x in seen:continue
   todo=[x];seen.add(x);n=0
   while todo:
    y=todo.pop();n+=1
    for z in adj[y]-seen:seen.add(z);todo.append(z)
   sizes.append(n)
 sizes=list(sizes);R=sum(sizes);J=len(sizes)
 return {'R':R,'J':J,'M':R-J,'sizes':dict(collections.Counter(sizes))}

def returns(S,route=0):
 hit=[0]*64;opp=[0]*64;first=[0]*64;risk=[0]*64;runs=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j];end=min(len(a),len(b));d=next((x for x in range(end) if a[x]!=b[x]),end)
  if d==0 or d==end:continue
  v=[a[d+k]==b[d+k] for k in range(1,min(65,end-d))]
  if route==0:
   alive=True
   for t,x in enumerate(v):
    hit[t]+=x;opp[t]+=1
    if alive:risk[t]+=1
    if x and alive:first[t]+=1;alive=False
  else:
   ix=next((t for t,x in enumerate(v) if x),len(v))
   for t in range(len(v)):hit[t]+=int(v[t]);opp[t]+=1;risk[t]+=int(t<=ix)
   if ix<len(v):first[ix]+=1
  full=[a[d+k]==b[d+k] for k in range(1,end-d)]
  start=None
  for t,x in enumerate(full+[False]):
   if x and start is None:start=t
   elif not x and start is not None:
    if t-start>=13:runs.append({'pair':[i,j],'start':d+1+start,'end':d+1+t,'lag':start+1,'length':t-start})
    start=None
 return {'hits':hit,'opportunities':opp,'first':first,'risk':risk,'runs':runs}

def mask(S):
 if len(S)<2 or min(len(S[0]),len(S[1]))<49:return None
 return ''.join('1' if a==b else '0' for a,b in zip(S[0][:49],S[1][:49]))

# The five historically declared passage exclusions, defined by coordinates only.
EXCLUDED={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def floors(S,H,cap=20000000):
 maps=[dict(h['arrows']) for h in H]
 extra=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) not in EXCLUDED for h in H]
 nc=0
 for i,f in enumerate(maps):
  for j,g in enumerate(maps[:i]):
   if not extra[i] and not extra[j]:continue
   for x in f.keys()&g.keys():
    if g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
 adj=collections.defaultdict(list);edges=[]
 for k,h in enumerate(H):
  for i,j,lo,hi,d,f,code in ((h['i'],h['j'],h['start'],h['end'],h['offset'],maps[k],2*k),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:u for u,v in maps[k].items()},2*k+1)):
   e=(i,j,lo,hi,d,f,code);edges.append(e);adj[i].append(e)
 best=bad=0
 for i,j,lo,hi,d,f,code in edges:
  for e in adj[j]:
   if e[1]==i:continue
   for q in adj[e[1]]:
    if q[1]!=i or d+e[4]+q[4]:continue
    lower=max(lo,e[2]-d,q[2]-d-e[4]);upper=min(hi,e[3]-d,q[3]-d-e[4])
    if lower>=upper:continue
    agree=fail=0
    for x in set(S[i][lower:upper]):
     if q[5][e[5][f[x]]]==x:agree+=1
     else:fail+=1
    bad+=fail
    if not fail:best=max(best,agree)
 count=nodes=0;capped=False
 def walk(root,at,seen,delta,lo,hi,first,last,depth):
  nonlocal count,nodes,capped
  nodes+=1
  if nodes>cap:capped=True;return
  for e in adj[at]:
   a,b,s,t,d,f,code=e
   if code==(last^1):continue
   lower=max(lo,s-delta);upper=min(hi,t-delta)
   if lower>=upper:continue
   if b==root:
    if depth+1<=8 and delta+d==0 and first<(code^1):count+=1
   elif depth+1<8 and b>root and b not in seen:walk(root,b,seen|{b},delta+d,lower,upper,first,code,depth+1)
   if capped or count>=69:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if capped or count>=69:break
  if capped or count>=69:break
 return {'passages':len(H),'extras':sum(extra),'closures':count,'closure_status':'UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad,'doubles':sum(a==b for s in S for a,b in zip(s,s[1:]))}

def qualify(f,r,g):
 hits=(f['passages']>=18 and f['extras']>=13 and f['closures']>=69 and f['closure_status']!='UNKNOWN' and f['noncommuting']>=119 and f['triangle_agreements']>=25 and f['triangle_failures']==0 and f['doubles']==0)
 h,o=r['hits'],r['opportunities'];s2=sum(h[:32]); bins=((0,4),(4,8),(8,16),(16,32),(32,64));occ=[sum(h[a:b])/sum(o[a:b]) if sum(o[a:b]) else None for a,b in bins]
 corner=bool(hits and 45<=s2<=95 and occ[0] is not None and occ[0]<=6/144 and occ[1] is not None and occ[1]>=8/144)
 Q=g['R']>=363 and g['J']>=111 and g['M']>=252
 return {'joint':bool(hits),'corner':corner,'Q':Q,'E':bool(corner and Q),'S2':s2,'E8':sum(h[:8])/s2 if s2 else None,'occupancy':occ}
