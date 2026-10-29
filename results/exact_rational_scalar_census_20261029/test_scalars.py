import itertools,random
from fractions import Fraction as F
from scalars import flatness,b,c6,direct_c6,s2
for n in range(5):
 for seq in itertools.product(range(3),repeat=n):
  assert flatness(seq,3)==(F(3*sum(seq.count(i)**2 for i in range(3))-n*n,n) if n else None)
seqs=[list(x) for n in range(4) for x in itertools.product(range(2),repeat=n)]
for a in seqs:
 for z in seqs:
  for masks in [(0,0),(1,2),(5,0)]:
   assert c6([a,z],masks,2)==direct_c6([a,z],masks,2)
   assert b([a,z],masks,2)==b([[1-v for v in a],[1-v for v in z]],masks,2)
assert s2([[0,0,1,0],[0,1,1,0]])==(2,2)
assert s2([[0],[1]])==(0,0)
assert s2([[0,1],[0,1,2]])==(0,0)
assert c6([[],[]],(0,0),2) is None
try:b([[1]],(0,0),2);raise AssertionError('invalid mask accepted')
except ValueError:pass
print('exhaustive histogram, pair-centering, mask, permutation and lag fixtures PASS')
