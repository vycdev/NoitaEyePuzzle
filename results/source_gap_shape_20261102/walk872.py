from common872 import *
import numpy as np
LIB=None

def prefix(rng):
 cut=[max(f for i,j,f in TREE if i==b or j==b)+1 for b in range(9)]
 u=UF();active=set()
 for b in range(9):active.update(range(OFF[b],OFF[b]+cut[b]))
 for i,j,f in TREE:
  for t in range(f):u.union(OFF[i]+t,OFF[j]+t)
 adj=collections.defaultdict(set)
 for i,j,f in TREE:
  a,b=u.root(OFF[i]+f),u.root(OFF[j]+f);adj[a].add(b);adj[b].add(a)
 for b,n in enumerate(cut):
  for t in range(1,n):a,c=u.root(OFF[b]+t-1),u.root(OFF[b]+t);adj[a].add(c);adj[c].add(a)
 colors={}
 for a in sorted({u.root(x)for x in active}):colors[a]=rng.choice([c for c in range(83)if c not in {colors[b]for b in adj[a]if b in colors}])
 return [[colors[u.root(OFF[b]+t)]for t in range(cut[b])]for b in range(9)],cut

def draw(trial,degree,switches,reference=False):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'walk872.dylib'));LIB.walk872.argtypes=[C.c_int,C.c_int]+[C.c_void_p]*2+[C.c_int]+[C.c_void_p]*5+[C.c_int,C.c_int,C.c_uint64]+[C.c_void_p]*4
 rng=random.Random(seed('walkcharts',trial,degree));heads,cut=prefix(rng);charts=[]
 for _ in L:p=list(range(83));rng.shuffle(p);charts.append(p)
 u=UF()
 for group in read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only']['classes']:
  ps=[OFF[x['body']]+x['position']for x in group]
  for p in ps[1:]:u.union(ps[0],p)
 active=[OFF[b]+t for b in range(9)for t in range(cut[b],L[b])];roots=sorted({u.root(p)for p in active});lookup={r:k for k,r in enumerate(roots)};ids={p:lookup[u.root(p)]for p in active}
 edges=sorted({tuple(sorted((ids[OFF[b]+t],ids[OFF[b]+t+1])))for b in range(9)for t in range(cut[b],L[b]-1)})
 ei={e:k for k,e in enumerate(edges)};triples=[];ff=[-1]*len(roots)
 for b,n in enumerate(L):
  first=ids[OFF[b]+cut[b]];ff[first]=charts[b].index(heads[b][-1])
  for t in range(cut[b],n-2):
   a,c,d=[ids[OFF[b]+t+k]for k in range(3)];triples.append((a,d,ei[tuple(sorted((a,c)))],ei[tuple(sorted((c,d)))]))
 arrays=[np.array(v,np.int32)for v in [[e[0]for e in edges],[e[1]for e in edges],*[list(x)for x in zip(*triples)],ff]]
 vals=np.empty(len(roots),np.int32);graph=np.empty((83,83),np.int32);restart=np.empty(len(edges),np.int32);info=np.zeros(4)
 attempt=0;rejected=[]
 while True:
  drawseed=seed('walk',trial,degree)if attempt==0 else seed('walk_redraw',trial,degree,attempt)
  rc=LIB.walk872(len(roots),len(edges),*[a.ctypes.data for a in arrays[:2]],len(triples),*[a.ctypes.data for a in arrays[2:]],degree,2000 if reference else switches,drawseed,vals.ctypes.data,graph.ctypes.data,restart.ctypes.data,info.ctypes.data)
  if not rc:break
  rejected.append(int(rc));attempt+=1
  assert(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<10800,'global time limit'
 abstract=[[int(vals[ids[OFF[b]+t]])for t in range(cut[b],n)]for b,n in enumerate(L)]
 S=[heads[b]+[charts[b][v]for v in row]for b,row in enumerate(abstract)]
 assert all(a!=b for s in S for a,b in zip(s,s[1:]));assert all(S[i][:f]==S[j][:f]and S[i][f]!=S[j][f]for i,j,f in TREE)
 for e,(a,b)in enumerate(edges):assert vals[a]!=vals[b]and(restart[e]or graph[vals[a],vals[b]])
 for a,b,e,f in triples:assert restart[e]or restart[f]or vals[a]!=vals[b]
 return S,dict(degree=degree,switches=2000 if reference else switches,squares=int(info[0]),completion_nodes=int(info[1]),restart_edges=int(info[2]),edges=len(edges),seconds=float(info[3]),no_plaintext=True,graph_attempts=attempt+1,graph_reject_codes=rejected),dict(abstract=abstract,graph=graph.tolist(),restarts=restart.tolist(),charts=charts,heads=heads)
