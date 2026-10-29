"""Exact likelihood for one named full N=7 scale-4 synthetic source text.
Directly sums motif placements, motif symbols, BE children and latent column values.
"""
from fractions import Fraction as Q
from itertools import permutations,product
from functools import lru_cache
A=3
GROUPS=[[[0,1,2],[3,4,5,6,7,8]],[[3],[4,6,7,8],[5]],[[4],[6,7,8]],[[6],[7],[8]],[[0],[1],[2]]]
OPENS=[5,5,5,2,3,2,4,4,4]
ACCEPT=[[0],[0,2],[0],[0,1,2],[0,1,2]]
CHOICES=list(product(*ACCEPT))
@lru_cache(maxsize=None)
def column(t,vals,hidden,be):
 # hidden = motif-replaced row bits; BE overrides motif and source values.
 group=GROUPS[t-2][be] if 2<=t<=6 else []
 if group and len({vals[i] for i in group})!=1:return Q(0)
 scale=Q(1,3) if group else Q(1)
 hidden|=sum(1<<i for i in group)
 fork=GROUPS[t-1] if 1<=t<=5 else []
 assignments=list(permutations(range(A),len(fork))) if fork else [()]
 acc=Q(0)
 for base in range(A):
  for ass in assignments:
   prob=Q(1)
   for i in range(9):
    if hidden>>i&1:continue
    initial=base
    for g,x in zip(fork,ass):
     if i in g:initial=x;break
    if t>OPENS[i]: prob*= Q(22,25) if vals[i]==initial else Q(3,50)
    elif vals[i]!=initial:prob=Q(0);break
   acc+=prob
 return scale*acc/(A*len(assignments))

def likelihood(rows):
 assert len(rows)==9 and all(len(r)==52 for r in rows)
 vals=[tuple(row[t] for row in rows) for t in range(52)]
 total=Q(0); possible=0
 for M in (2,3):
  starts=range(6,52-M-3+1); subtotal=Q(0)
  for be in CHOICES:
   for left in starts:
    for right in starts:
     masks=[0]*52; tokens=[None]*M; valid=True
     for body,start in ((1,left),(2,right)):
      for offset in (0,3):
       for j in range(M):
        t=start+offset+j
        overwritten=(2<=t<=6 and body in GROUPS[t-2][be[t-2]])
        if overwritten: continue
        x=rows[body][t]
        if tokens[j] is not None and tokens[j]!=x:valid=False;break
        tokens[j]=x; masks[t]|=1<<body
       if not valid: break
      if not valid: break
     if not valid:continue
     assert all(x is not None for x in tokens)
     possible+=1; p=Q(1,3**M)
     for t in range(52):
      b=be[t-2] if 2<=t<=6 else 0
      p*=column(t,vals[t],masks[t],b)
      if not p:break
     subtotal+=p
  total+=subtotal*Q(1,2*len(starts)**2)
 # Source rejection conditionalization is 6; all BE choices have probability 1/108.
 return total*Q(6,108),possible
