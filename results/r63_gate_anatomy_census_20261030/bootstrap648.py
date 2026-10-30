"""Whole-block, source-list book-stratified descriptive bootstrap."""
import collections
import numpy as np
import census648 as C

def bootstrap(rows,reps=2000):
 groups=collections.defaultdict(dict)
 for r in rows:groups[r['trial']][r['id']]=r
 trials=sorted(groups);assert all(set(groups[t])==set(C.ARMS) for t in trials)
 strata=collections.defaultdict(list)
 for t in trials:
  r=groups[t][C.ARMS[0]];strata[(r['language'],r['book']['id'])].append(t)
 rng=np.random.default_rng(64820261030);index={t:i for i,t in enumerate(trials)}
 mats={a:{f:np.asarray([groups[t][a][f] for t in trials],dtype=float) for f in ('J5','R','C5','J6','C6')} for a in C.ARMS}
 outcomes=collections.defaultdict(list)
 for rep in range(reps):
  indices=np.concatenate([rng.choice([index[t] for t in ids],size=len(ids),replace=True) for ids in strata.values()])
  for arm in C.ARMS:
   m=mats[arm];j=m['J5'][indices].sum();r=m['R'][indices].sum();c=m['C5'][indices].sum()
   for f in ('J5','R','C5','J6','C6'):outcomes[arm+':rate:'+f].append(float(m[f][indices].mean()))
   outcomes[arm+':C5/J5'].append(float(c/j) if j else None);outcomes[arm+':C5/R'].append(float(c/r) if r else None)
  for other in C.ARMS[1:]:
   for f in ('J5','R','C5','J6','C6'):outcomes[other+':difference:'+f].append(float((mats[C.ARMS[0]][f][indices]-mats[other][f][indices]).mean()))
 summary={}
 for key,vals in outcomes.items():
  v=[x for x in vals if x is not None];summary[key]={'replicates':reps,'undefined':len(vals)-len(v),'percentile_2_5_97_5':np.quantile(v,[.025,.975]).tolist() if v else None}
 return {'seed':64820261030,'resamples':reps,'strata':{f'{a}:{b}':len(x) for (a,b),x in strata.items()},'summary':summary}
