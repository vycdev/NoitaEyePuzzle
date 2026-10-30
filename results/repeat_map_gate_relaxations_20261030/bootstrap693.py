"""Whole-source-block stratified nonparametric resamples, one RNG and one thread."""
import collections
import numpy as np
from analysis693 import ARMS,EVENTS,GATES,UNDEFINED,outcomes,consume
SEED=69320261030
# Each vector contains arm allocated/eligible/Q/Q-and-not-C and the 18 event counts,
# then paired eligibility and 00/01/10/11 for every event.
def block_vector(rs):
 v=[]
 for arm in ARMS:
  r=rs.get(arm)
  if r is None:v.extend([0]*22)
  else:v.extend([1,int(r['eligible']),int(r['q']),int(r['q'] and r['eligible'] and bool(r['fail'])),*map(int,outcomes(r))])
 for arm in ARMS[1:]:
  a=rs.get('K0');b=rs.get(arm)
  for i in range(18):
   bits=[0]*5
   if a is not None and b is not None:
    if not a['eligible'] or not b['eligible']:bits[4]=1
    else:bits[2*int(outcomes(a)[i])+int(outcomes(b)[i])]=1
   v.extend(bits)
 for arm in ARMS:
  r=rs.get(arm);v.append(int(bool(r and UNDEFINED.intersection(r['reasons']))))
 for arm in ARMS[1:]:
  a,b=rs.get('K0'),rs.get(arm);v.append(int(bool(a and b and (UNDEFINED.intersection(a['reasons']) or UNDEFINED.intersection(b['reasons'])))))
 return v
WIDTH=5*22+4*18*5+9
def strata(rows):
 grouped=collections.defaultdict(list)
 for rs in consume(rows).values():
  r=rs['K0'];grouped[(r['language'],str(r['book']),len(rs))].append(block_vector(rs))
 return dict(sorted(grouped.items()))
def sample_matrices(rows,n=2000,seed=SEED):
 rng=np.random.default_rng(seed); out={'all':np.zeros((n,WIDTH),dtype=np.int64),'en':np.zeros((n,WIDTH),dtype=np.int64),'fi':np.zeros((n,WIDTH),dtype=np.int64)}
 for (lang,book,allocation),vecs in strata(rows).items():
  # Unique block vectors retain the exact empirical multiset, including paired arms.
  unique,counts=np.unique(np.asarray(vecs,dtype=np.int64),axis=0,return_counts=True)
  draws=rng.multinomial(len(vecs),counts/len(vecs),size=n)
  sums=draws@unique;out['all']+=sums;out[lang]+=sums
 return out
def interval(x):
 x=np.asarray(x,dtype=float);x=x[np.isfinite(x)]
 if not len(x):return {'lo':None,'hi':None,'defined':0}
 x.sort();n=len(x);return {'lo':round(float(x[max(0,int(np.ceil(.025*n))-1)]),8),'hi':round(float(x[max(0,int(np.ceil(.975*n))-1)]),8),'defined':n}
def div(a,b):
 return np.divide(a,b,out=np.full(a.shape,np.nan),where=b!=0)
def intervals(matrices):
 out={}
 for scope,m in matrices.items():
  result={'arms':{},'paired':{}}
  for i,arm in enumerate(ARMS):
   x=m[:,i*22:(i+1)*22];z={}
   for k,idx in [('allocated',0),('eligible',1),('Q',2),('Q_and_not_C_eligible',3)]:z[k]=interval(x[:,idx])
   z['excluded']=interval(x[:,0]-x[:,1]);z['undefined']=interval(m[:,470+i]);z['Q_and_not_C']=interval(x[:,2]-x[:,5])
   for j,e in enumerate(EVENTS):
    z[e+'_count']=interval(x[:,4+j]);z[e+'_per_allocated']=interval(div(x[:,4+j],x[:,0]));z[e+'_per_eligible']=interval(div(x[:,4+j],x[:,1]))
   for j,g in enumerate(GATES):
    z['new_C_'+g]=interval(x[:,6+j]-x[:,4]);z['new_E_'+g]=interval(x[:,14+j]-x[:,5]);z['recovered_fraction_'+g]=interval(div(x[:,14+j]-x[:,5],x[:,2]-x[:,5]));z['eligible_recovered_fraction_'+g]=interval(div(x[:,14+j]-x[:,5],x[:,3]))
   result['arms'][arm]=z
  for i,arm in enumerate(ARMS[1:]):
   z={};base=110+i*90
   for j,e in enumerate(EVENTS):
    y=m[:,base+j*5:base+j*5+5];den=y[:,:4].sum(axis=1)
    z[e]={k:interval(y[:,kidx]) for kidx,k in enumerate(('00','01','10','11','excluded'))};z[e]['undefined']=interval(m[:,475+i]);z[e]['defined_n']=interval(den);z[e]['difference']=interval(div(y[:,1]-y[:,2],den))
   result['paired'][arm]=z
  out[scope]=result
 return out
