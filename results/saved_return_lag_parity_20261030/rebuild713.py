"""Independent serialized report consumer, exact integer checks and float tolerance."""
import collections, itertools, json, math, pathlib
import numpy as np
from study713 import SEED
R=('K0','R_6_3','R_6_3_NULL'); B=((1,8),(9,16),(17,32),(33,64),(1,64))
def rebuild(rows):
 out={}; pairs=list(itertools.combinations(range(9),2)); by={(r['trial'],r['id']):r for r in rows}
 for lang in ('all','en','fi'):
  for role in R:
   for subset in ('all','own_corner','joint_corner'):
    group=[r for r in rows if r['id']==role and (lang=='all' or r['language']==lang) and (subset=='all' or (r['corner'] if subset=='own_corner' else by[r['trial'],'K0']['corner'] and by[r['trial'],'R_6_3']['corner']))]
    totals=[[sum(r['arrays'][v][i] for r in group) for i in range(64)] for v in range(4)]; bins=[]
    for lo,hi in B:
     oh=sum(totals[0][k-1] for k in range(lo,hi+1) if k%2);oo=sum(totals[1][k-1] for k in range(lo,hi+1) if k%2);eh=sum(totals[0][k-1] for k in range(lo,hi+1) if not k%2);eo=sum(totals[1][k-1] for k in range(lo,hi+1) if not k%2);a=oh/oo if oo else None;b=eh/eo if eo else None
     bins.append({'lag':[lo,hi],'odd_hits':oh,'odd_opportunities':oo,'even_hits':eh,'even_opportunities':eo,'odd_rate':a,'even_rate':b,'D':b-a if a is not None and b is not None else None})
    ps=[]
    for q,(i,j) in enumerate(pairs):
     z=[sum(r['pairs'][q][v] for r in group) for v in (3,4,5,6)];ps.append(dict(pair=[i,j],odd_hits=z[0],odd_opportunities=z[1],even_hits=z[2],even_opportunities=z[3]))
    out[f'{lang}/{role}/{subset}']=dict(n=len(group),bins=bins,hits=totals[0],opportunities=totals[1],first=totals[2],risk=totals[3],pairs=ps)
 return out

def render(c,primary,interval,undefined):
 s='|Scope|Role|Subset|Bin|Odd hits/opportunities|Even hits/opportunities|D|\n|---|---|---|---|---:|---:|---:|\n'
 for key in sorted(c):
  for b in c[key]['bins']:
   lo,hi=b['lag'];s+='|'+key.replace('/','|')+f"|{lo}–{hi}|{b['odd_hits']}/{b['odd_opportunities']}|{b['even_hits']}/{b['even_opportunities']}|{b['D']}|\n"
 return s+f'\nPaired group-mean contrast: {primary}; nearest-rank 95% interval: {interval}; undefined draws: {undefined}.\n'

def check_draws(rows,reported):
 ids=sorted({r['trial'] for r in rows});by={(r['trial'],r['id']):r for r in rows}; strata=collections.defaultdict(list)
 for i,t in enumerate(ids):strata[(by[t,'K0']['language'],by[t,'K0']['book'])].append(i)
 nd=reported['draw_count']; rng=np.random.default_rng(SEED); sample=[]
 for k in sorted(strata):
  ix=strata[k];sample.append(rng.choice(ix,(nd,len(ix)),replace=True))
 weights=np.zeros((nd,len(ids)))
 for s in sample:
  for j,row in enumerate(s):weights[j]+=np.bincount(row,minlength=len(ids))
 for key,z in reported['cells'].items():
  lang,role,subset=key.split('/');x=[];ds=[]
  for t in ids:
   r=by[t,role];valid=(lang=='all' or lang==r['language']) and (subset=='all' or (r['corner'] if subset=='own_corner' else by[t,'K0']['corner'] and by[t,'R_6_3']['corner']))
   h,o=r['arrays'][:2];od=sum(o[::2]);ed=sum(o[1::2]); d=(sum(h[1::2])/ed-sum(h[::2])/od) if od and ed else None
   x.append(sum(r['arrays'],[]) if valid else [0]*256);ds.append((d,1) if valid and d is not None else (0.,0))
  actual=weights@np.asarray(x,dtype=float); assert np.array_equal(actual,np.asarray(z['counts'])),key
  got=weights@np.asarray(ds,dtype=float);assert np.array_equal(got[:,1],z['group_D_n']) and np.allclose(got[:,0],z['group_D_sum'],rtol=0,atol=1e-10),key
  # groups include rows with undefined D.
  valid_counts=[]
  for t in ids:
   r=by[t,role];valid_counts.append(int((lang=='all' or lang==r['language']) and (subset=='all' or (r['corner'] if subset=='own_corner' else by[t,'K0']['corner'] and by[t,'R_6_3']['corner']))))
  assert np.array_equal(weights@valid_counts,z['groups']),key
 # Paired draws checked independently from group values.
 vals=[]
 for t in ids:
  d=[]
  for role in R[:2]:
   h,o=by[t,role]['arrays'][:2];a=sum(o[::2]);b=sum(o[1::2]);d.append(sum(h[1::2])/b-sum(h[::2])/a if a and b else None)
  vals.append(None if None in d else d[1]-d[0])
 for j,w in enumerate(weights):
  denom=sum(w[i] for i,v in enumerate(vals) if v is not None);num=sum(w[i]*v for i,v in enumerate(vals) if v is not None);actual=num/denom if denom else None; expected=reported['primary_draws'][j]
  assert (actual is None and expected is None) or (actual is not None and expected is not None and abs(actual-expected)<1e-10),j
 return True
