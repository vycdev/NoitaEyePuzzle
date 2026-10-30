"""Step 693 synthetic instrument; frozen T and eight removals."""
import collections, itertools, json
GATES=('s2','early','next','passage','extra','closure','noncommuting','triangle')
T=(363,111,252)
def edges(S,H):
 offsets=list(itertools.accumulate([0]+[len(s) for s in S]))
 return [(offsets[h['i']]+h['start']+k,offsets[h['j']]+h['other_start']+k) for h in H for k in range(h['length'])]
def uf(n,es):
 parent=list(range(n)); size=[1]*n
 def find(x):
  while parent[x]!=x:
   parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b in es:
  a=find(a);b=find(b)
  if a!=b:parent[b]=a;size[a]+=size[b]
 sizes=[size[i] for i in range(n) if parent[i]==i and size[i]>1]
 return sum(sizes),len(sizes),sum(x-1 for x in sizes)
def bfs(n,es):
 graph=[set() for _ in range(n)]
 for a,b in es:graph[a].add(b);graph[b].add(a)
 seen=set();sizes=[]
 for node in range(n):
  if node in seen:continue
  seen.add(node);stack=[node];size=0
  while stack:
   v=stack.pop();size+=1
   for w in graph[v]-seen:seen.add(w);stack.append(w)
  if size>1:sizes.append(size)
 return sum(sizes),len(sizes),sum(sizes)-len(sizes)
def valid_pairs(S):
 out=[]
 for i,j in itertools.combinations(range(len(S)),2):
  d=0
  while d<min(len(S[i]),len(S[j])) and S[i][d]==S[j][d]:d+=1
  if 0<d<min(len(S[i]),len(S[j])):out.append((i,j,d))
 return out
def lag_oracle(S):
 pairs=valid_pairs(S)
 positions=[[(i,j,d+k) for i,j,d in pairs if d+k<min(len(S[i]),len(S[j]))] for k in range(1,65)]
 return ([sum(S[i][t]==S[j][t] for i,j,t in x) for x in positions],[len(x) for x in positions])
def lag_scan(S):
 hits=[0]*64; opportunities=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];n=min(len(a),len(b));fork=next((k for k in range(n) if a[k]!=b[k]),n)
   if fork==0 or fork==n:continue
   for t in range(fork+1,min(n,fork+65)):
    k=t-fork-1;opportunities[k]+=1;hits[k]+=a[t]==b[t]
 return hits,opportunities
def gate(row,hits,opps):
 den0=sum(opps[:4]);den1=sum(opps[4:8]); status=row['closure_status']
 eligible=row['doubles']==0 and row['triangle_failures']==0 and status in ('EXACT','AT_LEAST') and den0>0 and den1>0
 bits=(45<=sum(hits[:32])<=95,144*sum(hits[:4])<=6*den0,144*sum(hits[4:8])>=8*den1,row['passages']>=18,row['extras']>=13,row['closures']>=69,row['noncommuting']>=119,row['triangle_agreements']>=25)
 return eligible,bits
def event(q,eligible,bits,remove=None):
 return bool(q and eligible and all(x for i,x in enumerate(bits) if i!=remove))
def summarize(rows):
 out={'n':len(rows),'baseline':0,'relaxed':[0]*8,'paired_01':0,'paired_10':0}
 for row in rows:
  e=event(row['q'],row['eligible'],row['bits']);out['baseline']+=e
  for i in range(8):out['relaxed'][i]+=event(row['q'],row['eligible'],row['bits'],i)
  if 'other' in row:
   e2=event(row['other']['q'],row['other']['eligible'],row['other']['bits']);out['paired_01']+=not e and e2;out['paired_10']+=e and not e2
 return out
def markdown(z):
 return '| n | baseline | '+ ' | '.join(GATES)+' |\n|---:|---:|'+ '|'.join(['---:']*8)+'|\n| '+str(z['n'])+' | '+str(z['baseline'])+' | '+' | '.join(map(str,z['relaxed']))+' |\n'
