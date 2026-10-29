"""Structure and scalar scoring; direct graph enumeration with capped closure search."""
import collections,itertools,math
from core import lcp,events,independent
from detector import OPEN
EXCEPT={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
FLOORS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def exceptional(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in EXCEPT

def structures(S,H):
 edges=[];adj=collections.defaultdict(list); offsets=collections.defaultdict(set);maps=[dict(h['arrows']) for h in H];nc=0
 for i,f in enumerate(maps):
  for j in range(i):
   if exceptional(H[i]) and exceptional(H[j]):continue
   g=maps[j]
   for a in f.keys()&g.keys():
    x=f.get(g[a]);y=g.get(f[a]);nc+=x is not None and y is not None and x!=y
 for k,h in enumerate(H):
  i,j=h['i'],h['j'];d=h['offset']; f=maps[k];offsets[i,j].add(d)
  for edge in [(i,j,h['start'],h['end'],d,f,2*k),(j,i,h['other_start'],h['other_end'],-d,{v:x for x,v in f.items()},2*k+1)]:edges.append(edge);adj[edge[0]].append(edge)
 best=bad=0
 for a,b,s,t,d,f,c in edges:
  for z in adj[b]:
   if z[1]==a:continue
   for w in adj[z[1]]:
    if w[1]!=a or d+z[4]+w[4]!=0:continue
    lo=max(s,z[2]-d,w[2]-d-z[4]);hi=min(t,z[3]-d,w[3]-d-z[4])
    if lo>=hi:continue
    fail=good=0
    for x in set(S[a][lo:hi]):
     if w[5][z[5][f[x]]]==x:good+=1
     else:fail+=1
    bad+=fail
    if not fail:best=max(best,good)
 count=nodes=0;capped=False
 def visit(root,at,seen,delta,lo,hi,first,last,depth):
  nonlocal count,nodes,capped
  nodes+=1
  if nodes>20000000:capped=True;return
  for a,b,s,t,d,f,code in adj[at]:
   if code==(last^1):continue
   low=max(lo,s-delta);high=min(hi,t-delta)
   if low>=high:continue
   if b==root:
    if depth+1<=8 and delta+d==0 and first<(code^1):count+=1
   elif depth+1<8 and b>root and b not in seen:visit(root,b,seen|{b},delta+d,low,high,first,code,depth+1)
   if capped or count>=69:return
 for root in range(9):
  for edge in adj[root]:
   a,b,s,t,d,f,code=edge
   if b>root:visit(root,b,{root,b},d,s,t,code,code,1)
   if capped or count>=69:break
  if capped or count>=69:break
 z=dict(passages=len(H),extras=sum(not exceptional(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=count,closure_status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
 z['hits']={k:z[k]>=v and not(k=='closures' and capped) and not(k=='triangle_agreements' and bad) for k,v in FLOORS.items()}
 return z

def score(S,H):
 data=structures(S,H);body=[x[n:] for x,n in zip(S,OPEN)];counts=collections.Counter(itertools.chain.from_iterable(body));n=sum(counts.values());data['b']=(83*sum(v*v for v in counts.values())-n*n)/n if n else None
 data['C6']=83/n*sum(2*(sum(body[i].count(a)*body[j].count(a) for a in range(83))-len(body[i])*len(body[j])/83) for i,j in itertools.combinations(range(9),2)) if n else None
 data['doubles']=sum(a==b for x in S for a,b in zip(x,x[1:]));data['S2']=0;near=0;lengths=[];whole=[];masks=0;fixed=False
 for i,j in itertools.combinations(range(9),2):
  x,y=S[i],S[j];r=events(x,y);assert r==independent(x,y)
  z=events(x,y,0);assert z==independent(x,y,0)
  d,rr,mask=r
  if 0<d<min(len(x),len(y)):
   for k in range(1,min(33,len(x)-d,len(y)-d)):
    if x[d+k]==y[d+k]:data['S2']+=1;near+=k<=8
  lengths.extend(e-s for s,e in rr);whole.extend(e-s for s,e in z[1]);masks+=mask
  if (i,j)==(0,1):fixed=mask
 data.update(E8=near/data['S2'] if data['S2'] else None,Lmax=max(lengths,default=0),whole_Lmax=max(whole,default=0),mask_count=masks,mask_any=bool(masks),E1W1_mask=fixed,run13=any(x>=13 for x in lengths),whole13=any(x>=13 for x in whole))
 return data
