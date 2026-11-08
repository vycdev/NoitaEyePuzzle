"""Crib-matched parent null: lock all C24 cells, public blocks and histograms."""
from m103_1187_models import *
from m103_1187_measure import independent_detect
import copy

def pattern(seq):
 d={};return [d.setdefault(a,len(d)) for a in seq]
def parent_null(parent,seed):
 hits=independent_detect(parent);fixed=[set(range(max(f for i,j,f in TREE if i==b or j==b)+1)) for b in range(9)]
 for b in range(9):fixed[b].update(range(24))
 for b in (0,1):fixed[b].update(range(49))
 for h in hits:
  for b,s in ((h['i'],h['s']),(h['j'],h['u'])):fixed[b].update(range(max(0,s-1),min(len(parent[b]),s+h['n']+1)))
 runs=[]
 for b,row in enumerate(parent):
  p=0
  while p<len(row):
   if p in fixed[b]:p+=1;continue
   end=p+1
   while end<len(row) and end not in fixed[b]:end+=1
   if end-p>=5:runs.append((b,p,end))
   p=end
 rng=random.Random(seed);old=pattern(sum(parent,[]))
 # Synthetic parents may have intrinsic adjacent doubles; retain their exact
 # count, rather than imposing an impossible no-double constraint on locks.
 doubles=lambda x:sum(a==b for row in x for a,b in zip(row,row[1:]))
 target=doubles(parent)
 for trial in range(10000):
  ct=copy.deepcopy(parent)
  for b,s,t in runs:
   blocks=[parent[b][p:min(p+4,t)] for p in range(s,t,4)];rng.shuffle(blocks);ct[b][s:t]=sum(blocks,[])
  changes=sum(a!=b for a,b in zip(sum(parent,[]),sum(ct,[])))
  if changes<30 or pattern(sum(ct,[]))==old or doubles(ct)!=target:continue
  checks=dict(lengths=list(map(len,ct))==L,histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,ct)),fixed=all(ct[b][t]==parent[b][t] for b in range(9) for t in fixed[b]),all_C24_cipher_cells=all(ct[b][:24]==parent[b][:24] for b in range(9)),copy_patterns=all(pattern(ct[h['i']][h['s']:h['t']])==pattern(ct[h['j']][h['u']:h['v']]) for h in hits),public_opening=all(next((t for t,(a,b) in enumerate(zip(ct[i],ct[j])) if a!=b),min(L[i],L[j]))==next((t for t,(a,b) in enumerate(zip(parent[i],parent[j])) if a!=b),min(L[i],L[j])) for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==[a==b for a,b in zip(parent[0][:49],parent[1][:49])],adjacent_double_count=doubles(ct)==target)
  assert all(checks.values());return dict(status='PASS',seed=seed,ciphertext=ct,changes=changes,checks=checks,runs=runs,trial=trial,locked_isomorphs=len(hits),law='Strictdetectedspansandborderslocked,first24everybodylocked,first49body0/1locked,forkprefixeslocked,4cellblockshuffleunlockedruns;exacthistogramsandadjacentdoublecount;seedonly,nosolverconditioning')
 return dict(status='CAP',seed=seed,reason='10000boundedconstructiveattempts',runs=runs)
if __name__=='__main__':x=read(sys.argv[1]);a=parent_null(x['parent'],x['seed']);b=parent_null(x['parent'],x['seed']);assert a==b;write(sys.argv[2],a|dict(seed_replayed=True))
