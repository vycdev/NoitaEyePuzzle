import itertools,json
from step184 import P,clock,save
clock('tiny_extra_start');n=5;S=[1,2,3,4,0];want=[2,3,4,0,1];pairs=list(itertools.combinations(range(n),2));found=None
for length in (0,2,4):
 for seq in itertools.product(pairs,repeat=length):
  p=S[:]
  for a,b in seq:p[a],p[b]=p[b],p[a]
  if p==want:found=list(seq)+[(0,1)]*(16-length);break
 if found is not None:break
assert found is not None and len(found)==16
p=S[:]
for a,b in found:p[a],p[b]=p[b],p[a]
assert p==want and all(p[r]!=1 for r in [0,1]);save('TINY_EXTRA.json',dict(other_action=p,other_transpositions=found,exact_16_and_universal_no_double=True,postseal_additional_control=True));clock('tiny_extra_checkpoint')
