"""Whole-block stratified bootstrap and independent summary reconstruction."""
import itertools, random, statistics
from redteam660 import reduce

def bootstrap(rows,arms,draws=2000,seed=6602026):
 groups={}
 for r in rows:groups.setdefault((r['language'],str(r['book'])),{}).setdefault(r['trial'],{})[r['arm']]=r
 cache={id(r):reduce(r['v']) for r in rows if r['status']=='OK' and r['v'] is not None}; rng=random.Random(seed); indices=[]; vals={(a,b,k):[] for a,b in itertools.combinations(arms,2) for k in ('T2','D2')}
 for _ in range(draws):
  chosen=[]
  for s in sorted(groups):
   ids=sorted(groups[s]); chosen.extend((s,ids[rng.randrange(len(ids))]) for _ in ids)
  indices.append(chosen)
  for (a,b,k),out in vals.items():
   delta=[];missing=0
   for s,t in chosen:
    block=groups[s][t];x=block.get(a);y=block.get(b)
    if not x or not y or x['status']!='OK' or y['status']!='OK': missing+=1;continue
    xx=cache[id(x)][k];yy=cache[id(y)][k]
    if xx is None or yy is None:missing+=1
    else:delta.append(xx-yy)
   out.append(None if missing or not delta else statistics.mean(delta))
 return indices,vals

def reconstruct(indices,rows,arms):
 lookup={(r['language'],str(r['book']),r['trial'],r['arm']):r for r in rows};out={}
 def calc(r,metric):
  v=[p[0] for p in r['v']];s=sum(v)
  return ((sum(sorted(v,reverse=True)[:2]) if metric=='T2' else v[0]+v[34])/s) if s else None
 cache={(id(r),k):calc(r,k) for r in rows if r['status']=='OK' and r['v'] is not None for k in ('T2','D2')}
 for a,b in itertools.combinations(arms,2):
  for metric in ('T2','D2'):
   draws=[]
   for draw in indices:
    vs=[]
    for (lang,book),trial in draw:
     x=lookup.get((lang,book,trial,a));y=lookup.get((lang,book,trial,b))
     if x is None or y is None or x['status']!='OK' or y['status']!='OK':vs=None;break
     xx,yy=cache[id(x),metric],cache[id(y),metric]
     if xx is None or yy is None:vs=None;break
     vs.append(xx-yy)
    draws.append(sum(vs)/len(vs) if vs else None)
   out[(a,b,metric)]=draws
 return out
