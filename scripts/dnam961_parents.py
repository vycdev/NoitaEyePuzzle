from dnam961_common import *
import random,collections
OFF=[sum(L[:b])for b in range(9)]
def lengths(v):return[n+int(v.get("keep0",False))for n in L]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i,j in itertools.combinations(range(9),2)]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
def standin(seed,v):
 rng=random.Random(seed);out=[[]for n in L]
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids=[node];end=L[node];children=[]
  else:ids,end,children=node
  seq=[];last=out[ids[0]][-1]if start else-1
  for t in range(start,end):
   opts=[c for c in range(83)if c!=last and(t>start or c not in exclude)];last=82 if t==0 else rng.choice(opts);seq.append(last)
  for b in ids:out[b]+=seq
  used=[]
  for child in children:used.append(grow(child,end,used))
  return seq[0]
 grow(TOPO,0)
 if v.get('keep0'):out=[[rng.choice([c for c in range(83)if c!=b[0]])]+b for b in out]
 return out

class Hit(C.Structure):
 _fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def arr(xs):return (C.c_int*len(xs))(*xs)
def structural(parent,seed,v=None):
 assert not(v or{}).get("keep0"), "BASE933_NULL_ONLY"
 assert list(map(len,parent))==L and all(type(x)is int and 0<=x<83 for b in parent for x in b)
 lib=C.CDLL(str(G/'null.dylib'));P=C.c_void_p;lib.discover881.argtypes=[P,P,C.c_int];lib.null759.argtypes=[P]*5+[C.c_uint64]+[P]*3
 flat=sum(parent,[]);hits=(Hit*4096)();n=lib.discover881(arr(flat),hits,4096);assert 0<=n<=4096,'DETECTOR_CAP';hs=list(hits[:n]);mask=[0]*1027;fixed=[0]*1027
 for b,o in enumerate([24,24,24,5,9,5,20,20,20]):
  for t in range(o+1):fixed[OFF[b]+t]=1
 for h in hs:
  for b,t in [(h.i,h.s-1),(h.i,h.t),(h.j,h.u-1),(h.j,h.v)]:
   if 0<=t<L[b]:fixed[OFF[b]+t]=1
  for t in range(h.n):mask[OFF[h.i]+h.s+t]=mask[OFF[h.j]+h.u+t]=1
 out=(C.c_int*1027)();perm=(C.c_int*83)();info=(C.c_int*11)();rc=lib.null759(arr(flat),arr(mask),arr(fixed),arr(OFF),arr(L),seed,out,perm,info);assert rc==0,('NULL_BUILD_BLOCKED',seed,rc)
 after=split(list(out));permutation=list(perm);assert sorted(permutation)==list(range(83));assert all(not fixed[p]or out[p]==flat[p]for p in range(1027));assert all(not mask[p]or out[p]==permutation[flat[p]]for p in range(1027))
 assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,after));assert all(x!=y for b in after for x,y in zip(b,b[1:]));assert all(after[i][:n]==after[j][:n]and after[i][n]!=after[j][n]for i,j,n in TREE)
 for h in hs:
  a=after[h.i][h.s:h.t];b=after[h.j][h.u:h.v];f={};back={}
  for x,y in zip(a,b):assert f.setdefault(x,y)==y and back.setdefault(y,x)==x
  assert len(a)==h.n and h.n-len(f)==h.rich and sum(x==y for x,y in zip(a,b))==h.literal
 changed=sum(x!=y for x,y in zip(flat,list(out)));assert changed>=30,'NULL_BUILD_BLOCKED_TOO_FEW_CHANGES'
 return after,dict(label='NULL_CERTIFIED',seed=seed,kernel='verbatim904/759 via930',parent_sha256=digest(parent),null_sha256=digest(after),detected_parent_blocks=n,all_blocks_and_boundaries_protected=True,histograms_preserved=True,opening_forks=36,no_doubles=True,changed_positions=changed,permutation=permutation,mask_positions=sum(mask),fixed_positions=sum(fixed),info=list(info))
