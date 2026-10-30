import json,sys
from collections import defaultdict
import numpy as np

def features(r):
 d={k:float(r[k]) for k in ('structural_joint','legal_joint','historical_joint','structural_corner','legal_corner','doubles','S2','guards','selected_guards')}
 d.update({'floor_'+k:float(v) for k,v in r['hits'].items()})
 d['E8']=r['E8'];d['opening_mean']=sum(r['prefix_lengths'])/len(r['prefix_lengths'])
 for i,(a,b) in enumerate(zip(r['bins_hits'],r['bins_opportunities'])):d['bin_'+str(i)]=a/b if b else None
 return d

def boot(rows):
 pairs=defaultdict(dict)
 for r in rows:pairs[r['trial']][r['arm']]=r
 strata=defaultdict(list)
 for p in pairs.values():
  a,b=p['NG'],p['guard'];x,y=features(a),features(b);key=(a['language'],a['book']['id'] if isinstance(a['book'],dict) else a['book']);strata[key].append({k:x[k]-y[k] for k in x if x[k] is not None and y[k] is not None})
 rng=np.random.default_rng(627820000);result={};keys=features(rows[0]).keys()
 for key in keys:
  if any(key not in v for group in strata.values() for v in group):continue
  diff=np.array([v[key] for group in strata.values() for v in group]); draws=np.zeros(10000)
  for group in strata.values():
   vals=np.array([v[key] for v in group]);draws+=vals[rng.integers(0,len(vals),size=(10000,len(vals)))].sum(axis=1)
  draws/=len(diff);result[key]={'mean':float(diff.mean()),'interval_95':[float(z) for z in np.quantile(draws,[.025,.975])]}
 return result
if __name__=='__main__':
 rows=[json.loads(s) for s in open(sys.argv[1])];open(sys.argv[2],'w').write(json.dumps(boot(rows),indent=2,sort_keys=True)+'\n')
