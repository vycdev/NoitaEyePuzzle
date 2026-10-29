import os, math, itertools, collections, json, time
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import numpy as np
from scipy.stats import binom,beta
from stage254 import O,G,dump,clock,rows
GRID=[32,48,64,96,128,192,256,384,512,768,1024]
def rank(n):return (n+39)//40,(39*n+39)//40
def distribution(parts):
 a=np.array([1.])
 for n,p in parts:a=np.convolve(a,binom.pmf(np.arange(n+1),n,p))
 return a
def law(parts):
 n=sum(t[0] for t in parts);lo,hi=rank(n)
 low=distribution([(m,p+e) for m,p,e in parts])[:lo].sum()
 high=distribution([(m,p) for m,p,e in parts])[hi:].sum()
 return [float(max(0,1-low-high)),float(low),float(high)]
def probs(a):
 n=len(a);return [sum(v<66 for v in a)/n,sum(v==66 for v in a)/n,sum(v>66 for v in a)/n]
def cp(x,n,alpha=.0125):return [0. if x==0 else float(beta.ppf(alpha/2,x,n-x+1)),1. if x==n else float(beta.ppf(1-alpha/2,x+1,n-x))]
def tests():
 for n in range(1,8):
  for w in [(1,0,0),(0,1,0),(0,0,1),(1,1,1),(2,1,3)]:
   p=[x/sum(w) for x in w];got=law([(n,p[0],p[1])]);tot=[0.,0.,0.];lo,hi=rank(n)
   for x in itertools.product(range(3),repeat=n):
    v=sorted([65,66,67][i] for i in x);c=0 if v[lo-1]<=66<=v[hi-1] else (1 if v[lo-1]>66 else 2)
    assert c==(0 if sum(i<2 for i in x)>=lo and sum(i==0 for i in x)<hi else (1 if sum(i<2 for i in x)<lo else 2))
    tot[c]+=math.prod(p[i] for i in x)
   assert max(abs(a-b) for a,b in zip(got,tot))<1e-11
 # independent exact rational enumeration, unequal strata
 from fractions import Fraction
 for n,m in [(2,3),(3,4)]:
  p=[Fraction(1,4),Fraction(1,2),Fraction(1,4)];q=[Fraction(2,3),Fraction(0),Fraction(1,3)];tot=[Fraction(0)]*3;lo,hi=rank(n+m)
  for x in itertools.product(range(3),repeat=n+m):
   v=sorted([65,66,67][i] for i in x);c=0 if v[lo-1]<=66<=v[hi-1] else (1 if v[lo-1]>66 else 2);tot[c]+=math.prod(p[i] for i in x[:n])*math.prod(q[i] for i in x[n:])
  assert max(abs(a-float(b)) for a,b in zip(law([(n,float(p[0]),float(p[1])),(m,float(q[0]),float(q[1]))]),tot))<1e-12
 assert rank(40)==(1,39) and rank(41)==(2,40)
 # fixed pilot, independent sorted samples, Hoeffding simultaneous bound < .024 at 16384
 rng=np.random.default_rng(254000000);pilot={}
 for n in [64,128]:
  for name,values,pp in [('below',[20,50,65],[.5,.4,.1]),('sides',[20,66,90],[.15,.05,.8])]:
   x=rng.choice(values,size=(16384,n),p=pp);x.sort(axis=1);lo,hi=rank(n);inc=np.mean((x[:,lo-1]<=66)&(x[:,hi-1]>=66));correct=inc if name=='sides' else 1-inc;assert correct>=.8
   exact=law([(n,sum(p for v,p in zip(values,pp) if v<66),sum(p for v,p in zip(values,pp) if v==66))]);assert abs(inc-exact[0])<.024
   pilot[f'{name}-{n}']=dict(inclusion=inc,correct=correct,exact=exact[0])
 dump(O/'CONTROLS.json',dict(status='PASS',tiny_exhaustive=True,unequal_strata_rational=True,ceil_boundaries=True,pilot=pilot,monte_carlo_draws=16384,simultaneous_hoeffding_error_bound=.024))
def make_tables(grid=GRID, only=None, prefix=""):
 a=json.loads((G/'recount_rows.json').read_text()); groups=collections.defaultdict(list)
 for r in a:groups[(r['study'],r['id']+ ('-assignment' if r['control'] else ''),r['language'])].append(r)
 names=sorted({(x,y) for x,y,z in groups});names=[x for x in names if only is None or x in only];tables=[];bounds=[]
 for study,name in names:
  sub={lang:groups[(study,name,lang)] for lang in ('en','fi')};assert all(sub.values())
  P={l:probs([r['S2'] for r in s]) for l,s in sub.items()};B={}
  for l,s in sub.items():
   vals=[r['S2'] for r in s];N=len(vals);lt=sum(v<66 for v in vals);le=sum(v<=66 for v in vals);B[l]=[cp(lt,N),cp(le,N)]
   bounds.append(dict(study=study,proxy=name,language=l,n=N,less=lt,equal=le-lt,greater=N-le,probabilities=P[l],p_lt_bound=B[l][0],p_le_bound=B[l][1],simultaneous_confidence='at least 95% per proxy across 4 binomial quantities, Bonferroni'))
  for n in grid:
   parts=[(n//2,P[l][0],P[l][1]) for l in ('en','fi')];v=law(parts)
   # monotone marginal-tail bounds; summing worst exclusions is conservative even when endpoints are jointly unattainable
   kL,kU=rank(n);dist=lambda pp:distribution([(n//2,pp[l]) for l in ('en','fi')])
   maxlow=dist({l:B[l][1][0] for l in B})[:kL].sum();maxhigh=dist({l:B[l][0][1] for l in B})[kU:].sum()
   minlow=dist({l:B[l][1][1] for l in B})[:kL].sum();minhigh=dist({l:B[l][0][0] for l in B})[kU:].sum()
   pool=probs([r['S2'] for s in sub.values() for r in s]); pooled=law([(n,pool[0],pool[1])]);tables.append(dict(study=study,proxy=name,n=n,inclusion=v[0],exclusion_below=v[1],exclusion_above=v[2],inclusion_bounds=[float(max(0,1-maxlow-maxhigh)),float(min(1,1-minlow-minhigh))],pooled_iid=pooled))
 dump(O/(prefix+'CATEGORY_BOUNDS.json'),bounds);dump(O/(prefix+'MAP.json'),tables)
 return tables,bounds,groups
def simulations(tables,groups):
 rng=np.random.default_rng(254000083);out=[]
 for study,name,n in [('234','TB3',64),('234','TB3',256),('234','T0',128),('229','TB3-S0',64),('229','GX-S1',1024)]:
  arrays=[]
  for l in ('en','fi'):
   v=[r['S2'] for r in groups[(study,name,l)]];arrays.append(rng.choice(v,size=(4096,n//2)))
  x=np.concatenate(arrays,axis=1);x.sort(axis=1);lo,hi=rank(n);k=int(np.sum((x[:,lo-1]<=66)&(x[:,hi-1]>=66)));exact=next(r['inclusion'] for r in tables if (r['study'],r['proxy'],r['n'])==(study,name,n));interval=cp(k,4096,alpha=.001)
  assert interval[0]<=exact<=interval[1];out.append(dict(study=study,proxy=name,n=n,successes=k,draws=4096,interval_99_9=interval,exact=exact))
 dump(O/'SIMULATION_CHECK.json',out)
if __name__=='__main__':
 clock('engine pilot and controls');t=time.monotonic();tests();clock('engine controls checkpoint');print('seconds',time.monotonic()-t)
