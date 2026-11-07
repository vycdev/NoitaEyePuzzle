"""Exact83-cell linear puzzle clock: observable coordinates, no key supplied.

For J=S^-1+2I+3S overF83 on an83ring, J^83=6I. Its83output
Krylov rows have rank83. Thus the first83clock values are independent key
coordinates and every later clock is6^q times coordinate t mod83.
"""
from sd1151_models import *
@lru_cache(None)
def matrices(n=83):
 row=[1]+[0]*(n-1);K=[]
 for _ in range(n):K.append(row);row=[(row[(j+1)%n]+2*row[j]+3*row[(j-1)%n])%n for j in range(n)]
 a=[r[:]+[int(i==j) for j in range(n)] for i,r in enumerate(K)]
 for col in range(n):
  pivot=next(i for i in range(col,n) if a[i][col]);a[col],a[pivot]=a[pivot],a[col];q=pow(a[col][col],-1,n);a[col]=[(x*q)%n for x in a[col]]
  for i in range(n):
   if i!=col and a[i][col]:q=a[i][col];a[i]=[(x-q*y)%n for x,y in zip(a[i],a[col])]
 assert all(a[i][:n]==[int(i==j) for j in range(n)] for i in range(n))
 return tuple(map(tuple,K)),tuple(tuple(row[n:]) for row in a)
def basis_from_state(state,n=83):return [sum(x*y for x,y in zip(row,state))%n for row in matrices(n)[0]]
def state_from_basis(basis,n=83):return [sum(x*y for x,y in zip(row,basis))%n for row in matrices(n)[1]]
def solve_linear(ct,A=27):
 tick=time.monotonic();D=[set(range(83)) for _ in range(83)];raws=[];position=0
 for b,row in enumerate(ct):
  iv={y:x for x,y in enumerate(M97['chart'](b))};rr=[]
  for t,g in enumerate(row):
   position+=1;z=g if t<49 else iv[g];rr.append(z);r=t%83;scale=pow(6,t//83,83);inverse=pow(scale,-1,83);D[r]&={inverse*(z-a)%83 for a in range(A)}
   if not D[r]:return dict(status='UNSAT',complete=True,seconds=time.monotonic()-tick,first_death=dict(status='EXACT_DEATH',death=position),proof='Independent observable clock-coordinate domain is empty; exact83x83Krylov rank and J^83=6I certify completeness.')
  raws.append(rr)
 basis=[min(x) for x in D];state=state_from_basis(basis);key=dict(state=state);pt=[[(z-pow(6,t//83,83)*basis[t%83])%83 for t,z in enumerate(row)] for row in raws];inverse_check('CA_LINEAR',key,pt,ct)
 return dict(status='SAT',complete=True,key=key,plaintext=pt,seconds=time.monotonic()-tick,unique=all(len(x)==1 for x in D),key_count=math.prod(map(len,D)),selection='Minimum independently legal observable coordinate at clocks0..82; exact inverseKrylov map to the physical83-cell state. No score, source answer, or key information.')

def nice_key(seed=None):
 rng=random.Random(seed)
 basis=[(t*pow(6,-1,83))%83 if t<=10 else rng.randrange(83) if seed is not None and t<50 else t for t in range(83)];state=state_from_basis(basis);assert basis_from_state(state)==basis
 stream=M97['ca_stream']('CA_LINEAR',state);assert all(stream[t]==t%83 for t in range(50,94));return dict(state=state)
