import collections, hashlib, itertools, json, pathlib, sys
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
FLOORS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def ae(h): return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
def edges_from(S,H):
 edges=[]
 for k,h in enumerate(H):
  i,j=h['i'],h['j']; a,b=h['start'],h['other_start']; n=h['length']
  assert 0<=i<j<len(S) and 0<=a<=a+n<=len(S[i]) and 0<=b<=b+n<=len(S[j])
  assert h['end']==a+n and h['other_end']==b+n and h['offset']==b-a
  pairs=set(zip(S[i][a:a+n],S[j][b:b+n])); m=dict(pairs); inv={y:x for x,y in pairs}
  assert len(pairs)==len(m)==len(inv) and set(map(tuple,h['arrows']))==pairs
  edges.extend([(i,j,a,a+n,b-a,m,2*k),(j,i,b,b+n,a-b,inv,2*k+1)])
 return edges

def check_cycle(codes,edges):
 es=[edges[c] for c in codes]; assert 2<=len(es)<=8
 vertices=[e[0] for e in es]; assert len(set(vertices))==len(vertices) and vertices[0]==min(vertices)
 assert all(es[k][1]==es[(k+1)%len(es)][0] and es[(k+1)%len(es)][6]!=(es[k][6]^1) for k in range(len(es)))
 assert codes[0]<(codes[-1]^1)
 delta=0; lo=-10**9; hi=10**9
 for e in es: lo=max(lo,e[2]-delta); hi=min(hi,e[3]-delta); delta+=e[4]
 assert delta==0 and lo<hi
 return [lo,hi]

def compute(S,H,cap=20000000,stop=69):
 edges=edges_from(S,H); outgoing=collections.defaultdict(list)
 for e in edges: outgoing[e[0]].append(e)
 offsets=collections.defaultdict(set)
 for h in H: offsets[h['i'],h['j']].add(h['offset'])
 nc=0; maps=[dict(h['arrows']) for h in H]
 for i,j in itertools.combinations(range(len(H)),2):
  if ae(H[i]) and ae(H[j]):continue
  f,g=maps[i],maps[j]
  for x in f.keys() & g.keys():
   if g[x] in f and f[x] in g: nc+=f[g[x]]!=g[f[x]]
 best=bad=0
 for e in edges:
  for f in outgoing[e[1]]:
   if f[1]==e[0]:continue
   for g in outgoing[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]); hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if lo>=hi:continue
    values=set(S[e[0]][lo:hi]); outcomes=[g[5][f[5][e[5][x]]] for x in values]
    failures=sum(x!=y for x,y in zip(values,outcomes));bad+=failures
    if not failures:best=max(best,len(values))
 witnesses=[]; states=0; exhausted=True
 # Stack holds paths with their intersection projected to the minimum root.
 for root in range(len(S)):
  stack=[]
  for e in reversed(outgoing[root]):
   if e[1]>root:stack.append(([e[6]],frozenset((root,e[1])),e[1],e[4],e[2],e[3]))
  while stack:
   if states>=cap:exhausted=False;break
   codes,seen,at,delta,lo,hi=stack.pop();states+=1
   for e in outgoing[at]:
    if e[6]==(codes[-1]^1):continue
    low=max(lo,e[2]-delta); high=min(hi,e[3]-delta)
    if low>=high:continue
    if e[1]==root:
     if delta+e[4]==0 and codes[0]<(e[6]^1):
      c=codes+[e[6]];witnesses.append(c)
      if len(witnesses)>=stop:break
    elif len(codes)+1<8 and e[1]>root and e[1] not in seen:
     stack.append((codes+[e[6]],seen|{e[1]},e[1],delta+e[4],low,high))
   if len(witnesses)>=stop:break
  if not exhausted or len(witnesses)>=stop:break
 status='AT_LEAST' if len(witnesses)>=stop else 'EXACT' if exhausted else 'UNKNOWN'
 result=dict(passages=len(H),extras=sum(not ae(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=len(witnesses),closure_status=status,noncommuting=nc,triangle_agreements=best,triangle_failures=bad,states=states,witnesses=witnesses)
 return result

def hits(g):return {k:(g[k]>=v and (k!='closures' or g['closure_status']!='UNKNOWN') and (k!='triangle_agreements' or g['triangle_failures']==0)) for k,v in FLOORS.items()}
def verify(S,H,g):
 e=edges_from(S,H); w=g['witnesses'];assert len(w)==len({tuple(c) for c in w})==g['closures']
 for codes in w:
  path=[e[c] for c in codes]; n=len(path)
  assert 2<=n<=8 and len({x[0] for x in path})==n and path[0][0]==min(x[0] for x in path)
  assert all(path[k][1]==path[(k+1)%n][0] and codes[(k+1)%n]!=(codes[k]^1) for k in range(n))
  assert codes[0]<(codes[-1]^1)
  shifts=[sum(x[4] for x in path[:k]) for k in range(n)]
  assert sum(x[4] for x in path)==0
  assert max(x[2]-d for x,d in zip(path,shifts)) < min(x[3]-d for x,d in zip(path,shifts))
 assert g['closure_status'] in ('EXACT','UNKNOWN','AT_LEAST') and (g['closure_status']!='AT_LEAST' or len(w)>=69)
 return True

def digest(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def read(p):
 with open(p) as f:return [json.loads(x) for x in f]
def write(p,rows):
 with open(p,'w') as f:
  for r in rows:f.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
