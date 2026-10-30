"""Independent recursive graph recount; no producer counter imports."""
from collections import defaultdict
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def graph(S,H,cap=20000000):
 def ae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
 adj=defaultdict(list);edges=[];maps=[dict(h['arrows']) for h in H];nc=0
 for i,f in enumerate(maps):
  for j in range(i):
   g=maps[j]
   if ae(H[i]) and ae(H[j]):continue
   nc+=sum(f.get(g[x])!=g.get(f[x]) for x in f.keys() & g.keys() if g[x] in f and f[x] in g)
 for i,h in enumerate(H):
  f=maps[i]; es=[(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)]
  for e in es:edges.append(e);adj[e[0]].append(e)
 best=bad=0
 for a,b,lo,hi,d,f,code in edges:
  for _,c,l2,h2,d2,g,_ in adj[b]:
   if c==a:continue
   for _,end,l3,h3,d3,h,_ in adj[c]:
    if end!=a or d+d2+d3:continue
    lower=max(lo,l2-d,l3-d-d2);upper=min(hi,h2-d,h3-d-d2)
    if lower>=upper:continue
    labels=set(S[a][lower:upper]);fail=sum(h[g[f[x]]]!=x for x in labels);bad+=fail
    if not fail:best=max(best,len(labels))
 count=nodes=0;unknown=False
 def walk(root,at,visited,delta,lo,hi,first,last,depth):
  nonlocal count,nodes,unknown
  nodes+=1
  if nodes>cap:unknown=True;return
  for _,to,l,h,d,_,code in adj[at]:
   if code==(last^1):continue
   L=max(lo,l-delta);U=min(hi,h-delta)
   if L>=U:continue
   if to==root:
    if depth+1<=8 and delta+d==0 and first<(code^1):count+=1
   elif depth+1<8 and to>root and to not in visited:walk(root,to,visited|{to},delta+d,L,U,first,code,depth+1)
   if count>=69 or unknown:return
 for root in range(9):
  for _,to,l,h,d,_,code in adj[root]:
   if to>root:walk(root,to,{root,to},d,l,h,code,code,1)
   if count>=69 or unknown:break
  if count>=69 or unknown:break
 return {'noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad,'closures':count,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT'}
