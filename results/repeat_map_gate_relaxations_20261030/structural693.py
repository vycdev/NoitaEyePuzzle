"""Independent discovery and structural reconstruction for synthetic validation."""
import collections,itertools
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def discover(S):
 cut=[]
 for i,a in enumerate(S):
  prefix=[0]
  for b in S[:i]:
   prefix.append(next((p for p,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b))))
  cut.append(max(prefix))
 results=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j]
  for offset in range(1-len(a),len(b)):
   lower=max(cut[i],cut[j]-offset,0,-offset);upper=min(len(a),len(b)-offset)
   if upper-lower<24:continue
   previous=None
   for start in range(lower,upper):
    forward={};inverse={};end=start;equal=0
    while end<upper:
     x,y=a[end],b[end+offset]
     if (x in forward and forward[x]!=y) or (y in inverse and inverse[y]!=x):break
     forward[x]=y;inverse[y]=x;equal+=x==y;end+=1
    length=end-start
    if end!=previous and length>=24 and equal*4<=length and length-len(forward)>=3:
     results.append(dict(i=i,j=j,start=start,end=end,other_start=start+offset,other_end=end+offset,offset=offset,length=length,strength=length-len(forward),distinct=len(forward),literal_equalities=equal,arrows=[list(pair) for pair in sorted(forward.items())]))
    previous=end
 return results

def floors(S,H):
 def anchor(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in ANCHORS
 maps=[dict(h['arrows']) for h in H];noncommuting=0;links=[];offsets=collections.defaultdict(set)
 for ix,h in enumerate(H):
  f=maps[ix];offsets[h['i'],h['j']].add(h['offset'])
  for j in range(ix):
   if anchor(h) and anchor(H[j]):continue
   g=maps[j]
   for x in set(f)&set(g):
    if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:noncommuting+=1
  links.append((h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*ix))
  links.append((h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*ix+1))
 by=collections.defaultdict(list)
 for e in links:by[e[0]].append(e)
 best=failures=0
 for a in links:
  for b in by[a[1]]:
   if b[1]==a[0]:continue
   for c in by[b[1]]:
    if c[1]!=a[0] or a[4]+b[4]+c[4]!=0:continue
    low=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]);high=min(a[3],b[3]-a[4],c[3]-a[4]-b[4])
    labels=set(S[a[0]][low:high]) if low<high else set()
    bad=sum(c[5][b[5][a[5][x]]]!=x for x in labels);failures+=bad
    if not bad:best=max(best,len(labels))
 closure=0
 def visit(root,at,seen,offset,lo,hi,first,last,depth):
  nonlocal closure
  if closure>=69:return
  for e in by[at]:
   if e[6]==(last^1):continue
   left=max(lo,e[2]-offset);right=min(hi,e[3]-offset)
   if left>=right:continue
   if e[1]==root:
    if depth+1<=8 and offset+e[4]==0 and first<(e[6]^1):closure+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:
    visit(root,e[1],seen|{e[1]},offset+e[4],left,right,first,e[6],depth+1)
   if closure>=69:return
 for root in range(len(S)):
  for e in by[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if closure>=69:break
  if closure>=69:break
 return {'passages':len(H),'extras':sum(not anchor(h) for h in H),'closures':closure,'closure_status':'AT_LEAST' if closure>=69 else 'EXACT','noncommuting':noncommuting,'triangle_agreements':best,'triangle_failures':failures,'max_offsets':max((len(v) for v in offsets.values()),default=0)}
