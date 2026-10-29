import itertools, json, random, time, hashlib, sys, math
from pathlib import Path
from scipy.stats import beta
R=Path('results/coset_finite_cycle_certificates_20261029'); G=R/'generated'
K=(-5,1,2,8); SIZES=(20,21,22,20); SEED=192000000

def inv(m): return {v:k for k,v in m.items()}
def compose(a,b): return {x:a[y] for x,y in b.items() if y in a} # a after b
def differences(ms):
 out=[]
 for i,j in itertools.permutations(range(4),2):
  d=compose(inv(ms[i]),ms[j])
  if d: out.append((f'{i+1}{j+1}',K[j]-K[i],d))
 return out
# Word is application order; each signed difference is separately oriented.
def engine(ms, all_counts=False):
 ds=differences(ms); n=len(ds); best=None; counts={'words':0,'zero_words':0,'zero_domain_points':0,'commutators':0,'commutator_domain_points':0}
 def visit(word,exp,m):
  nonlocal best
  counts['words']+=1
  if exp==0:
   counts['zero_words']+=1; counts['zero_domain_points']+=len(m)
   bad=next((x for x in sorted(m) if m[x]!=x),None)
   if bad is not None:
    c={'kind':'zero','word':[ds[i][0] for i in word],'exponent':0,'start':bad,'end':m[bad]}
    if best is None or (len(word),c['word'])<(len(best['word']),best['word']): best=c
  if len(word)<4:
   for i,(_,e,d) in enumerate(ds):
    q=compose(d,m)
    if q: visit(word+(i,),exp+e,q)
 for i,(_,e,d) in enumerate(ds): visit((i,),e,d)
 for a in range(n):
  for b in range(n):
   # inverse of D_ij is D_ji; use actual inverted partial map
   seq=[ds[a][2],ds[b][2],inv(ds[a][2]),inv(ds[b][2])]
   m=seq[0]
   for d in seq[1:]: m=compose(d,m)
   counts['commutators']+=1; counts['commutator_domain_points']+=len(m)
   bad=next((x for x in sorted(m) if m[x]!=x),None)
   if bad is not None:
    ids=[ds[a][0],ds[b][0],ds[a][0][::-1],ds[b][0][::-1]]
    c={'kind':'commutator','word':ids,'exponent':0,'start':bad,'end':m[bad]}
    if best is None or (4,ids)<(len(best['word']),best['word']): best=c
 cycle=None
 for name,e,d in ds:
  if e%83:
   for x in sorted(d):
    if d[x]==x:
     cycle={'difference':name,'exponent':e,'label':x}; break
  if cycle: break
 return {'certificate':best,'cycle':cycle,'counts':counts,'differences':len(ds)}
# Independent checker directly walks maps: M_j then inverse M_i, no composition routine.
