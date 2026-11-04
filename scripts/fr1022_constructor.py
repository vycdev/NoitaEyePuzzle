"""Unchanged 1017 form constructor, task-owned imports only."""
from fr1022_common import *
from fr1022_models import readers,pull
from fr1022_plants import menu_plant
def known(entry,A):
 k=[[ABC[A].index(c)for c in s]for s in entry['prefixes']]
 for b in[0,1]:
  for t in range(24,28):k[b][t]=-1
 for t in range(24,30):k[2][t]=-1
 return k

def make_return(e,source,A,seed):
 # Supplied synthetic key conditions the disclosed differ/return mask.
 # The task authorizes the same conditioning for fresh owner gates.
 kr=random.Random(seed+10000);w=[kr.choice(d)for d in[list(range(A)),list(range(A)),[0],[0]]];q=list(range(83));kr.shuffle(q);rs=readers(A);P=[pull('M61_A4',tuple(w),a,A)for a in range(A)];rng=random.Random(seed+5000)
 texts=[[ABC[A].index(c)for c in s]for s in e['prefixes']];d=list(range(83))
 for a in texts[0][:24]:d=[d[p]for p in P[a]]
 for attempt in range(100000):
  ds=[d[:],d[:]];branches=[[],[]];good=True
  for t in range(4):
   a,b=rng.randrange(A),rng.randrange(A)
   if(t==0 and len({a,b,texts[2][24]})<3)or ds[0][rs[a]]==ds[1][rs[b]]:good=False;break
   branches[0].append(a);branches[1].append(b);ds=[[ds[j][p]for p in P[c]]for j,c in enumerate([a,b])]
  if good and ds[0][rs[texts[0][28]]]==ds[1][rs[texts[1][28]]]:break
 else:raise AssertionError('No return-conditioned form draw in100000trials')
 for b in[0,1]:texts[b][24:28]=branches[b]
 edited=dict(e,prefixes=[''.join(ABC[A][a]for a in b)for b in texts]);ans,ct=menu_plant(edited,source,A,seed)
 assert ans['w']==w and ans['q']==q and ct[0][28]==ct[1][28]and all(ct[0][t]!=ct[1][t]for t in range(24,28));ans.update(return_conditioning_attempts=attempt+1,original_entry=e['id'],return_conditioned=True)
 return ans,ct

