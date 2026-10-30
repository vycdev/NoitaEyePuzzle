"""Whole-pair, fixed-stratum resamples of every primitive summary."""
import os
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
import collections,numpy as np
from scipy.stats import binom
ARMS=('R_6_3','K0')
def vector(pair):
 a,b=pair;v=[int((int(a['C5']),int(b['C5']))==(i,j)) for i in (0,1) for j in (0,1)]
 for r in pair:v.extend([int(r['J5']),int(r['C5']),r['S2'],r['E8'] or 0,int(r['E8'] is not None)]+r['lag_hits']+r['lag_opportunities'])
 return v

def draws(pairs,seed,draws=2000,audit=False):
 groups=collections.defaultdict(list)
 for p in sorted(pairs,key=lambda q:q[0]['trial']):groups[p[0]['language'],p[0]['book']].append(p)
 rng=np.random.default_rng(seed);result={};names={}
 for (lang,book),group in sorted(groups.items()):
  vals=np.asarray([vector(p) for p in group],dtype=np.float64);ix=rng.integers(0,len(group),size=(draws,len(group)))
  weights=np.empty((draws,len(group)),dtype=np.int32)
  for i in range(draws):weights[i]=np.bincount(ix[i],minlength=len(group))
  sums=weights@vals
  if audit:
   for i in range(0,draws,100):np.testing.assert_allclose(sums[i:i+100],vals[ix[i:i+100]].sum(axis=1),rtol=1e-12,atol=1e-10)
  key=f'{lang}_{book}';result[key]=sums;names[key]={'language':lang,'book':book,'n':len(group)}
 for scope,keys in [('all',list(names))]+[(f'language_{lang}',[k for k in names if names[k]['language']==lang]) for lang in ('en','fi')]+[(f'delete_{names[k]["book"]}',[z for z in names if z!=k]) for k in names]:
  if not keys:continue
  total=sum(result[k] for k in keys);langs=sorted(set(names[k]['language'] for k in keys));std=sum(result[k]/(names[k]['n']*len(langs)*sum(names[x]['language']==names[k]['language'] for x in keys)) for k in keys)
  # first 4 columns are states; next blocks contain J5,C5,S2,E8 and 64 hit/64 opportunity counts.
  result[scope+'_total']=total;result[scope+'_standardized']=std;result[scope+'_p']=binom.sf(total[:,2]-1,total[:,1]+total[:,2],.5)
 return result,names
