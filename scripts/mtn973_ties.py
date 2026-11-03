"""Ciphertext-only pinned759 maximal-isomorph detector and frozen symmetric trim."""
from mtn973_common import *
class Hit(C.Structure):
 _fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def discover(ct):
 assert list(map(len,ct))==L
 lib=C.CDLL(str(G/'detect.dylib'));lib.discover881.argtypes=[C.c_void_p,C.c_void_p,C.c_int];cap=128
 while True:
  hs=(Hit*cap)();n=lib.discover881(integers(flatten(ct)),hs,cap)
  if n>=0:return[{k:getattr(h,k)for k in ['i','j','s','t','u','v','d','n','rich','literal']}for h in hs[:n]]
  cap=max(2*cap,-n);assert cap<100000

def T(ciphertext,m=None):
 """No truth/crib/model inputs. Trim m characters from BOTH ends of every hit."""
 if m is None:m=read(R/'TIE_FREEZE.json')['m']
 hits=discover(ciphertext);pairs=set()
 for h in hits:
  for k in range(m,h['n']-m):
   a=OFF[h['i']]+h['s']+k;b=OFF[h['j']]+h['u']+k;pairs.add(tuple(sorted((a,b))))
 return dict(m=m,passages=hits,pairs=[list(p)for p in sorted(pairs)],pair_count=len(pairs),positions=len({p for ab in pairs for p in ab}),ciphertext_sha256=digest(ciphertext))

def roots(ct,pairs):
 """DSU roots are earliest in the engine's (time,body) order, never body-major."""
 lengths=list(map(len,ct));offset=[sum(lengths[:i])for i in range(len(ct))];total=sum(lengths);rank={offset[b]+t:(t,b)for b,n in enumerate(lengths)for t in range(n)};parent=list(range(total))
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b in pairs:
  assert 0<=a<total and 0<=b<total
  a=find(a);b=find(b)
  if rank[a]>rank[b]:a,b=b,a
  parent[b]=a
 return[-1 if find(i)==i else find(i)for i in range(total)]
