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
  start=None
  for t,x in enumerate(v+[False]):
   if x and start is None:start=t
   elif not x and start is not None:
    if t-start>=13:runs.append({'pair':[i,j],'start':d+1+start,'end':d+1+t,'lag':start+1,'length':t-start})
    start=None
 return {'hits':hit,'opportunities':opp,'first':first,'risk':risk,'runs':runs}

def mask(S):
 if len(S)<2 or min(len(S[0]),len(S[1]))<49:return None
 return ''.join('1' if a==b else '0' for a,b in zip(S[0][:49],S[1][:49]))
