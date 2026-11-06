"""Explicit cumulative-state puzzle designs with nonlinear copy charts.

The body chart switches at public clock 49, an inherited modeling limitation
from 1085. No chart is fitted to Eye data. All output names are free.
"""
from m92_1120_common import *
from functools import lru_cache
ABC=ALPH='abcdefghijklmnopqrstuvwxyz '
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j): return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
def lcp(a,b): return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(xs):
 d={};return [d.setdefault(x,len(d)) for x in xs]
FAMILIES=['CUBIC','QUINTIC','SEPTIC','RECIPROCAL','POWER_LADDER','RECIPROCAL_SHIFT','BITREVERSE','TERNARY_REVERSE','FARO','QUADRATIC_SORT','CUBIC_SORT','GRAY']
SECOND=['CUBIC_JUMP','POWER_LADDER_JUMP','BITREVERSE_JUMP','QUADRATIC_SORT_JUMP','CUBIC_SORT_JUMP','GRAY_JUMP']
PERSONAS=['lichenometry chronologist','holographic interferometer calibrator','tessellated pavement setter','bobbin-lace pricking archivist']
@lru_cache(None)
def inherited_steps(model,n=83,A=27):
 if not model.endswith('_JUMP') or n!=83: return tuple(range(1,A+1))
 # New cubic ranking; the irregular-step principle is credited to1085.
 candidates=range(2,n)
 return tuple([1]+sorted(candidates,key=lambda d:((d**3+11*d*d+17*d)%n,d))[:A-1])
def walkperm(n,kind):
 base=2 if kind in ['BITREVERSE','GRAY','FARO'] else 3
 width=1
 while base**width<n:width+=1
 total=base**width
 def f(x):
  if kind=='GRAY':return x^(x>>1)
  if kind=='FARO':return (2*x)%(total-1) if x!=total-1 else x
  digits=[]
  for _ in range(width):digits.append(x%base);x//=base
  v=0
  for d in digits:v=base*v+d
  return v
 assert sorted(map(f,range(total)))==list(range(total))
 p=[]
 for x in range(n):
  y=f(x)
  for _ in range(total):
   if y<n:break
   y=f(y)
  else:raise AssertionError('Cycle walk did not return')
  p.append(y)
 assert sorted(p)==list(range(n));return p
@lru_cache(None)
def inherited_chart(model,b,n=83):
 if b==0:return tuple(range(n))
 kind=model.removesuffix('_JUMP')
 if kind in ['CUBIC','QUINTIC','SEPTIC','RECIPROCAL','POWER_LADDER','RECIPROCAL_SHIFT']:
  exponents=[e for e in range(2,n-1) if math.gcd(e,n-1)==1]
  requested={'CUBIC':3,'QUINTIC':5,'SEPTIC':7,'RECIPROCAL':n-2}.get(kind)
  e=requested if requested and math.gcd(requested,n-1)==1 else exponents[(b-1)%len(exponents)]
  if kind=='POWER_LADDER':e=exponents[(3*b-1)%len(exponents)]
  p=[pow(x,e,n) for x in range(n)]
  if kind=='RECIPROCAL_SHIFT':p=[p[(x+b)%n] for x in range(n)]
 elif kind in ['BITREVERSE','TERNARY_REVERSE','FARO','GRAY']:
  g=walkperm(n,kind);p=list(range(n))
  for _ in range(b):p=[g[x] for x in p]
 elif kind in ['QUADRATIC_SORT','CUBIC_SORT']:
  power=2 if kind=='QUADRATIC_SORT' else 3
  p=sorted(range(n),key=lambda x:((x**power+(2*b+1)*x)%n,x))
 else:raise ValueError(model)
 # A body-dependent translation avoids making every chart equal. It is public.
 p=[(x+3*b+1)%n for x in p]
 assert sorted(p)==list(range(n));return tuple(p)
def encode(model,q,texts,naming=None,n=83,A=27,switch=49):
 naming=list(range(n)) if naming is None else naming;out=[];D=steps(model,n,A)
 for b,row in enumerate(texts):
  z=q;cy=[];ph=chart(model,b,n)
  for t,a in enumerate(row):
   z=(z+D[a])%n;cy.append(naming[z if t<switch else ph[z]])
  out.append(cy)
 return out
def decode(model,q,ct,naming,n=83,A=27,switch=49):
 pos={y:x for x,y in enumerate(naming)};out=[];D={v:a for a,v in enumerate(steps(model,n,A))}
 for b,row in enumerate(ct):
  inv={y:x for x,y in enumerate(chart(model,b,n))};z=q;pt=[]
  for t,y in enumerate(row):
   s=pos[y] if t<switch else inv[pos[y]];a=D.get((s-z)%n)
   if a is None:return None
   pt.append(a);z=s
  out.append(pt)
 return out
def structural(ct):
 freq=collections.Counter(sum(ct,[]));total=sum(map(len,ct))
 return dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==k for i,j,k in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(freq),pearson=sum((freq[i]-total/83)**2/(total/83) for i in range(83)))

# Step1120 codebooks are fixed before synthetic draws and core calls.
NEW_MODELS=['ODD_RANK','SQUARE_RANK','TRIANGLE_RANK','GOLDEN_RANK','BITRANK_H0','BITRANK_H1','SYMMETRIC_RANK','RECIPROCAL_RANK','FIBONACCI_RANK']
@lru_cache(None)
def steps(model,n=83,A=27):
 if model not in NEW_MODELS:return inherited_steps(model,n,A)
 if n!=83:return tuple(range(1,A+1))
 if model=='ODD_RANK':values=list(range(1,2*A,2))
 elif model=='SQUARE_RANK':values=[(a*a)%n for a in range(1,n)]
 elif model=='TRIANGLE_RANK':values=[(a*(a+1)//2)%n for a in range(1,n)]
 elif model=='SYMMETRIC_RANK':values=[x for a in range(1,14) for x in [a,n-a]]+[14]
 elif model=='RECIPROCAL_RANK':values=[pow(a,-1,n) for a in range(1,n)]
 elif model=='FIBONACCI_RANK':values=[1]+sorted(range(2,n),key=lambda d:((d*d+34*d)%n,d))
 elif model=='GOLDEN_RANK':values=[1]+sorted(range(2,n),key=lambda d:((51*d)%n,d))
 else:values=[1]+sorted(range(2,n),key=lambda d:(d^(d>>1),d))
 out=[]
 for v in values:
  if v and v not in out:out.append(v)
  if len(out)==A:break
 assert len(out)==A and len(set(out))==A and 0 not in out
 return tuple(out)
@lru_cache(None)
def chart(model,b,n=83):
 if model not in NEW_MODELS:return inherited_chart(model,b,n)
 if b==0:return tuple(range(n))
 A=27 if n==83 else 2;D=list(steps(model,n,A));tail=[x for x in range(1,n) if x not in D]
 # The codebook itself supplies the complete permutation: read its A action
 # sites, then all other nonzero sites in ascending order. Zero stays fixed.
 base=[0]+D+tail
 if model=='BITRANK_H1':base=[base.index(x) for x in range(n)]
 assert sorted(base)==list(range(n))
 out=list(range(n))
 for _ in range(b):out=[base[x] for x in out]
 return tuple(out)
