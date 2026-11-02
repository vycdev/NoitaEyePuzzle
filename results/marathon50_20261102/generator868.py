"""Message-free Potts coloring, with independently charted copied suffixes."""
from common868 import *
from source868 import merge_passages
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
 for a in sorted({u.root(x)for x in active}):
  forbidden={colors[b]for b in adj[a]if b in colors};colors[a]=rng.choice([c for c in range(83)if c not in forbidden])
 return [[colors[u.root(OFF[b]+t)]for t in range(cut[b])]for b in range(9)],cut

def draw(trial,interacting):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'observe868.dylib'));LIB.potts868.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_uint64,C.c_int,C.c_int,C.c_void_p]
 rng=random.Random(seed('pottsgeometry',trial));prefixes,cut=prefix(rng);charts=[]
 for _ in range(9):p=list(range(83));rng.shuffle(p);charts.append(p)
 u=UF()
 for group in read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only']['classes']:
  ps=[OFF[x['body']]+x['position']for x in group]
  for p in ps[1:]:u.union(ps[0],p)
 active=[OFF[b]+t for b in range(9)for t in range(cut[b],L[b])];roots=sorted({u.root(p)for p in active});lookup={r:k for k,r in enumerate(roots)};ids={p:lookup[u.root(p)]for p in active};edges=set();forbidden=[-1]*len(roots)
 for b,n in enumerate(L):
  for gap in [1,2,4]:
   for t in range(cut[b],n-gap):
    a,c=ids[OFF[b]+t],ids[OFF[b]+t+gap]
    if a!=c:edges.add((min(a,c),max(a,c),gap))
  p=ids[OFF[b]+cut[b]];v=charts[b].index(prefixes[b][-1]);assert forbidden[p]in [-1,v];forbidden[p]=v
 ed=sorted(edges);aa=np.array([e[0]for e in ed],np.int32);bb=np.array([e[1]for e in ed],np.int32);ty=np.array([e[2]for e in ed],np.int32);ff=np.array(forbidden,np.int32);values=np.empty(len(roots),np.int32)
 rc=LIB.potts868(len(roots),len(ed),aa.ctypes.data,bb.ctypes.data,ty.ctypes.data,ff.ctypes.data,seed('pottscolors',trial,interacting),200,int(interacting),values.ctypes.data);assert rc==0
 S=[prefixes[b]+[charts[b][int(values[ids[OFF[b]+t]])]for t in range(cut[b],n)]for b,n in enumerate(L)]
 assert all(a!=b for s in S for a,b in zip(s,s[1:]))
 for i,j,f in TREE:assert S[i][:f]==S[j][:f]and S[i][f]!=S[j][f]
 # All supplied windows remain bijective; output charts vary by body.
 for h in read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']:
  f={};iv={}
  for k in range(h['length']):
   a=S[h['i']][h['start']+k];b=S[h['j']][h['other_start']+k]
   assert a not in f or f[a]==b;assert b not in iv or iv[b]==a;f[a]=b;iv[b]=a
 return S
