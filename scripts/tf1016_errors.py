"""Byte-for-byte1011 gate error law, with imports confined to1016."""
from tf1016_common import *
from tf1016_search import cost

def corrupt(known,A,e,seed):
 rng=random.Random(seed);out=[r[:]for r in known];edits=[]
 private=all(len(r)>OPEN[b]for b,r in enumerate(known))
 shared=e if not private else(1 if e==2 or seed%2==0 else 0)
 groups=[[(b,t)for b in range(9)]for t in rng.sample(range(2),shared)]
 for b,row in enumerate(known):
  for t in rng.sample(range(OPEN[b],len(row)),e-shared):groups.append([(b,t)])
 for coords in groups:
  b,t=coords[0];old=known[b][t];assert all(known[c][u]==old for c,u in coords)
  new=rng.choice([a for a in range(A)if cost(old,a,A,True)])
  for c,u in coords:out[c][u]=new
  edits.append(dict(coordinates=coords,old=old,new=new,paid=1))
 assert all(sum(cost(x,y,A,True)for x,y in zip(a,b))==e for a,b in zip(known,out));return out,edits

def truecrib(base,A,seed):
 _,edits=corrupt(base,A,1,seed)
 out=[b[:]for b in base];rng=random.Random(seed+77)
 for ed in edits:
  coords=ed['coordinates'];b,t=coords[0];old=base[b][t];allowed=[]
  for a in range(A):
   if not cost(old,a,A,True):continue
   trial=[r[:]for r in out]
   for c,u in coords:trial[c][u]=a
   if all(n>=len(trial[i])or n>=len(trial[j])or trial[i][n]!=trial[j][n]for i,j,n in TREE):allowed.append(a)
  assert allowed;new=rng.choice(allowed)
  for c,u in coords:out[c][u]=new
  ed.update(old=old,new=new)
 assert all(sum(cost(a,b,A,True)for a,b in zip(x,y))==1 for x,y in zip(base,out))
 return out,edits
