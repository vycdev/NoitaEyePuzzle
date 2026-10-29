"""Six preregistered structural floors, derived from canonical isomorph spans."""
import collections,itertools
OPEN=[24,24,24,5,9,5,20,20,20]
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
LIMIT={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def ae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
def evaluate(S,H):
 maps=[dict(h['arrows']) for h in H]; edges=[];adj=collections.defaultdict(list);offs=collections.defaultdict(set)
 for ix,h in enumerate(H):
  i,j=h['i'],h['j'];f=maps[ix];d=h['offset'];offs[i,j].add(d)
  for edge in [(i,j,h['start'],h['end'],d,f,2*ix),(j,i,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()},2*ix+1)]:edges.append(edge);adj[edge[0]].append(edge)
 nc=0
 for i,f in enumerate(maps):
  for j in range(i):
   if ae(H[i]) and ae(H[j]):continue
   g=maps[j]
   for a in f.keys() & g.keys():
    x=g.get(f[a]);y=f.get(g[a]);nc+=int(x is not None and y is not None and x!=y)
 best=bad=0
 for e in edges:
  a,b,lo,hi,d,f,_=e
  for z in adj[b]:
   if z[1]==a:continue
   for w in adj[z[1]]:
    if w[1]!=a or d+z[4]+w[4]!=0:continue
    l=max(lo,z[2]-d,w[2]-d-z[4]);r=min(hi,z[3]-d,w[3]-d-z[4])
    if l>=r:continue
    vals=[w[5][z[5][f[x]]]==x for x in set(S[a][l:r])]
    bad+=vals.count(False)
    if all(vals):best=max(best,len(vals))
 closures=0
 def walk(root,at,visited,offset,lo,hi,first,last,depth):
  nonlocal closures
  for e in adj[at]:
   if e[6]==(last^1):continue
   l=max(lo,e[2]-offset);r=min(hi,e[3]-offset)
   if l>=r:continue
   if e[1]==root:
    if 2<=depth+1<=8 and offset+e[4]==0 and first<(e[6]^1):closures+=1
   elif depth+1<8 and e[1]>root and e[1] not in visited:
    walk(root,e[1],visited|{e[1]},offset+e[4],l,r,first,e[6],depth+1)
   if closures>=69:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if closures>=69:break
  if closures>=69:break
 vals={'passages':len(H),'extras':sum(not ae(h) for h in H),'max_offsets':max(map(len,offs.values()),default=0),'closures':closures,'noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad}
 vals['hits']={k:vals[k]>=v and (k!='triangle_agreements' or bad==0) for k,v in LIMIT.items()};vals['joint']=all(vals['hits'].values())
 return vals

def scalars(S, OPEN):
 c=[collections.Counter(s[n:]) for s,n in zip(S,OPEN)]; ns=[len(s)-n for s,n in zip(S,OPEN)];N=sum(ns);tot=sum(c,collections.Counter())
 b=(83*sum(v*v for v in tot.values())-N*N)/N
 cross=sum(2*(c[i][a]-ns[i]/83)*(c[j][a]-ns[j]/83) for i in range(9) for j in range(i+1,9) for a in range(83))
 return {'b':b,'C6':83*cross/N,'doubles':sum(x==y for s in S for x,y in zip(s,s[1:]))}
