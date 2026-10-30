"""Separate literal packet audit; independent floor, return-run, mask and BFS."""
import collections,itertools
from literal703 import discover
SKIP={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def check(q,r):
 S=q['S'];H=discover(S);assert H==q['H']
 # Traverse graph directly from position pairs.
 adj=collections.defaultdict(set)
 for h in H:
  for x,y in zip(range(h['start'],h['end']),range(h['other_start'],h['other_end'])):
   a=(h['i'],x);b=(h['j'],y);adj[a].add(b);adj[b].add(a)
 unvisited=set(adj);sizes=[]
 while unvisited:
  todo=[unvisited.pop()];count=0
  while todo:
   x=todo.pop();count+=1
   for y in adj[x]&unvisited:unvisited.remove(y);todo.append(y)
  sizes.append(count)
 assert (sum(sizes),len(sizes),sum(sizes)-len(sizes))==(r['R'],r['J'],r['M'])
 hits=[0]*64;op=[0]*64;first=[0]*64;risk=[0]*64;runs=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j];m=min(len(a),len(b));d=next((k for k in range(m) if a[k]!=b[k]),m)
  if d==0 or d==m:continue
  indices=[t for t in range(d+1,m) if a[t]==b[t]];v=set(indices);earliest=indices[0] if indices else m
  for t in range(d+1,min(m,d+65)):
   k=t-d-1;op[k]+=1;hits[k]+=int(t in v);risk[k]+=int(t<=earliest)
   if t==earliest:first[k]+=1
  for start in indices:
   if start-1 in v:continue
   end=start
   while end in v:end+=1
   if end-start>=13:runs.append({'pair':[i,j],'start':start,'end':end,'lag':start-d,'length':end-start})
 assert hits==r['lag'] and op==r['opportunities'] and first==r['first'] and risk==r['risk'] and runs==r['runs']
 assert ''.join(str(int(S[0][i]==S[1][i])) for i in range(49))==r['mask49']
 maps=[dict(x['arrows']) for x in H];nc=0
 for i,j in itertools.combinations(range(len(H)),2):
  xi=tuple(H[i][k] for k in ('i','j','start','other_start','length'));xj=tuple(H[j][k] for k in ('i','j','start','other_start','length'))
  if xi in SKIP and xj in SKIP:continue
  f,g=maps[i],maps[j]
  for x in set(f)&set(g):
   if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:nc+=1
 assert nc==r['noncommuting'] and sum(tuple(h[k] for k in ('i','j','start','other_start','length')) not in SKIP for h in H)==r['extras'] and len(H)==r['passages']
 edges=[];at=collections.defaultdict(list)
 for n,h in enumerate(H):
  for a,b,start,end,d,f,code in ((h['i'],h['j'],h['start'],h['end'],h['offset'],maps[n],2*n),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in maps[n].items()},2*n+1)):
   e={'a':a,'b':b,'lo':start,'hi':end,'d':d,'map':f,'code':code};edges.append(e);at[a].append(e)
 best=bad=0
 for x in edges:
  for y in at[x['b']]:
   if y['b']==x['a']:continue
   for z in at[y['b']]:
    if z['b']!=x['a'] or x['d']+y['d']+z['d']!=0:continue
    lo=max(x['lo'],y['lo']-x['d'],z['lo']-x['d']-y['d']);hi=min(x['hi'],y['hi']-x['d'],z['hi']-x['d']-y['d'])
    if lo>=hi:continue
    values=set(S[x['a']][lo:hi]);ok=sum(z['map'][y['map'][x['map'][v]]]==v for v in values);bad+=len(values)-ok
    if ok==len(values):best=max(best,ok)
 assert (best,bad)==(r['triangle_agreements'],r['triangle_failures'])
 # Independent stack expansion in the same declared traversal order and cap.
 count=nodes=0;capped=False
 for root in range(9):
  for start in at[root]:
   if start['b']<=root:continue
   stack=[(start['b'],frozenset((root,start['b'])),start['d'],start['lo'],start['hi'],start['code'],start['code'],1,0,False)]
   while stack and count<69 and not capped:
    cur,seen,delta,lo,hi,firstcode,last,depth,index,entered=stack.pop()
    if not entered:
     nodes+=1
     if nodes>20000000:capped=True;break
    if index>=len(at[cur]):continue
    e=at[cur][index];stack.append((cur,seen,delta,lo,hi,firstcode,last,depth,index+1,True))
    if e['code']==(last^1):continue
    lower=max(lo,e['lo']-delta);upper=min(hi,e['hi']-delta)
    if lower>=upper:continue
    b=e['b']
    if b==root:
     if depth+1<=8 and delta+e['d']==0 and firstcode<(e['code']^1):count+=1
    elif depth+1<8 and b>root and b not in seen:stack.append((b,seen|{b},delta+e['d'],lower,upper,firstcode,e['code'],depth+1,0,False))
   if count>=69 or capped:break
  if count>=69 or capped:break
 status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT'
 assert (count,status)==(r['closures'],r['closure_status'])
