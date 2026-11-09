"""Unchanged FREEZE1193 structural parent construction, owned storage."""
from cj1220_common import *
import collections,ctypes as C,itertools,copy
LENGTHS=L;OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
defs(ROOT/'scripts/efrt959_nulls.py',{'pattern','equivalent','independent_blocks','masks','certificate','Hit','arr','library','native_blocks','generate'},globals())

def parents(ct,seeds):
 hits=independent_blocks(ct)
 assert native_blocks(ct,'938_943')==hits
 packets=[]
 for seed in seeds:
  n,c=generate(ct,seed,hits=hits)
  assert c['label']=='NULL_CERTIFIED'
  assert digest(n)!=digest(ct)
  packets.append(dict(ct=n,certificate=c,seed=seed))
 assert len({digest(x['ct'])for x in packets})==len(seeds)
 return packets

def synthetic_parent(seed):
 """Public-structure glyph fixture, not a cipher recovery/gate plant."""
 rng=random.Random(seed)
 def sequence(n,alphabet):
  values=[rng.randrange(alphabet)]
  for _ in range(n-1):
   x=rng.randrange(alphabet-1);values.append(x+(x>=values[-1]))
  return values
 for attempt in range(1000):
  rows=[sequence(n,83)for n in L]
  for b in range(1,9):
   k=max(fork(i,b)for i in range(b));i=next(i for i in range(b)if fork(i,b)==k)
   rows[b][:k]=rows[i][:k]
  for t in range(24,49):
   if MASK[t]:rows[1][t]=rows[0][t]
   else:
    rows[1][t]=rng.choice([x for x in range(83)if x!=rows[0][t]and(t!=24 or x!=rows[2][t])])
  for group,starts in [([0,1,2],[54,57,60]),([3,4,5,6,7,8],[50,52,54,56,58,60])]:
   core=sequence(34,16)
   if any(x==y for x,y in zip(core,core[1:])):break
   for b,t in zip(group,starts):
    p=list(range(83));rng.shuffle(p);rows[b][t:t+34]=[p[x]for x in core]
  else:
   if all(lcp(rows[i],rows[j])==k for i,j,k in TREE)and all(x!=y for r in rows for x,y in zip(r,r[1:]))and len(set(sum(rows,[])))==83:return rows
 raise RuntimeError('Synthetic structural fixture budget')
