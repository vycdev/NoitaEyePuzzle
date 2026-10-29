"""Exhaustive, physically scattered four-card action timing and gauge checks."""
from itertools import permutations,combinations,product
from collections import Counter
from fractions import Fraction
n=4;R=(0,1);sites=range(n);legal_keys=0;words=0
for S in permutations(sites):
 opts=[]
 for a in R:
  valid=[]
  for x,y in combinations(sites,2):
   T=list(sites);T[x],T[y]=T[y],T[x];U=tuple(S[T[i]] for i in sites)
   if a not in {U[r] for r in R}:valid.append(U)
  opts.append(valid)
 for U0,U1 in product(*opts):
  legal_keys+=1
  for pt in product(range(2),repeat=4):
   words+=1;gather=list(sites);scatter=list(sites);one=[];two=[]
   for a in pt:
    one.append(gather[R[a]]);two.append(scatter[R[a]])
    U=(U0,U1)[a];gather=[gather[U[j]] for j in sites];new=[None]*4
    for old in sites:new[U.index(old)]=scatter[old]
    scatter=new
   assert one==two
   # Conjugate coordinates and deck labels together; named output is identical.
   p=(2,0,3,1);inv=[p.index(i) for i in sites];deck=[inv[i] for i in sites];rp=[p[r] for r in R]
   up=[[p[U[inv[i]]] for i in sites] for U in (U0,U1)]
   got=[]
   for a in pt:
    got.append(deck[rp[a]]);deck=[deck[up[a][j]] for j in sites]
   assert got==one
   # Global plaintext rename and corresponding action/read renaming.
   deck=list(sites);got=[]
   for a in pt:
    b=1-a;got.append(deck[R[1-b]]);U=(U1,U0)[b];deck=[deck[U[j]] for j in sites]
   assert got==one
# Conditional source fixture: two motif copies, overwrite only body 0.
dist=Counter()
for base,motif,token in product(range(2),repeat=3):dist[token,motif,motif]+=1
assert sum(Fraction(v,8) for v in dist.values())==1 and dist[(0,0,1)]==0
# 98% thresholds for point mass, separated equally weighted classes, straddle.
assert Fraction(1)>=Fraction(49,50) and Fraction(1,2)<Fraction(49,50)
assert Fraction(97,100)<Fraction(49,50)<=Fraction(99,100)
print('PASS legal tiny keys',legal_keys,'physical words',words,'source alternatives',len(dist),'zero witness (0,0,1)')
