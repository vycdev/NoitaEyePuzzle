"""Nonrename block nulls preserving the task's complete detected-copy facts.

The1079block shuffle is restricted to unlocked intervals. First49E1/W1,
fork boundaries, and every detected span are fixed literally. This is stricter
than preserving isomorphism. Original relation geometry need not be exhaustive
on the child. No exchangeability, mixing or randomization p-value is claimed.
"""
from m86_1084_models import *
import ctypes
import numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
_ns=dict(globals());defs(ROOT/'scripts/m85_1079_nulls.py',{'exclusion'},_ns)
exclusion=_ns['exclusion']
def make_null(m,parent,seed,truth=None):
 hits=independent_detect(parent);fixed=[set(range(max(fork(min(i,j),max(i,j))for j in range(9)if j!=i)+1))for i in range(9)]
 for i in [0,1]:fixed[i].update(range(49))
 for h in hits:
  for b,start in [(h['i'],h['s']),(h['j'],h['u'])]:fixed[b].update(range(max(0,start-1),min(len(parent[b]),start+h['n']+1)))
 runs=[]
 for i,row in enumerate(parent):
  p=0
  while p<len(row):
   if p in fixed[i]:p+=1;continue
   end=p+1
   while end<len(row)and end not in fixed[i]:end+=1
   if end-p>=5:runs.append((i,p,end))
   p=end
 rng=random.Random(seed);old=pattern(sum(parent,[]));rejections=[]
 for attempt in range(10000):
  child=copy.deepcopy(parent)
  for i,p,end in runs:
   blocks=[parent[i][s:min(s+4,end)]for s in range(p,end,4)];rng.shuffle(blocks);child[i][p:end]=sum(blocks,[])
  reason=None;cert=None
  if any(a==b for row in child for a,b in zip(row,row[1:])):reason='boundary_double'
  elif pattern(sum(child,[]))==old:reason='rename_or_unchanged'
  elif sum(a!=b for a,b in zip(sum(parent,[]),sum(child,[])))<30:reason='too_few_changes'
  elif truth is not None:
   cert=exclusion(m,truth,child)
   if cert is None:reason='parent_text_still_legal'
  if reason:rejections.append(dict(attempt=attempt,reason=reason));continue
  checks=dict(lengths=list(map(len,child))==L,histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child)),forks=all(lcp(child[i],child[j])==k for i,j,k in TREE),mask49=[a==b for a,b in zip(child[0][:49],child[1][:49])]==MASK,no_doubles=not any(a==b for row in child for a,b in zip(row,row[1:])),fixed=all(child[i][p]==parent[i][p]for i in range(9)for p in fixed[i]),isomorphs=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])for h in hits),not_common_renaming=pattern(sum(child,[]))!=old)
  assert all(checks.values()),checks
  return child,dict(seed=seed,attempt=attempt,rejections=rejections,checks=checks,detected_blocks=[{k:h[k]for k in ['i','j','s','t','u','v','n']}for h in hits],runs=runs,fixed_positions=[sorted(v)for v in fixed],changes=sum(a!=b for a,b in zip(sum(parent,[]),sum(child,[]))),all83parent_resets_excluded=cert is not None,parent_plaintext_exclusion=cert,law='1079block shuffle restricted to unlocked intervals,4character blocks plus final remainder; all original detected spans and borders locked literally, exact first49/forks/no-double/histograms; global equality must change and >=30cells change. Max10000deterministic attempts; no recovery-output conditioning.')
 raise RuntimeError('Frozen10000block-null attempts exhausted')
