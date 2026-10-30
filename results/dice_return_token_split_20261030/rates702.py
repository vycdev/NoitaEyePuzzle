#!/Users/vycdev/eyeloop/venv/bin/python
import json,math,collections
import numpy as np
import split702 as s
G=s.G

def rate(o,h): return h/o if o else None
def intervals(a):
 z=sorted(x for x in a if x is not None); n=len(z); return {'interval':[z[math.ceil(.025*n)-1],z[math.ceil(.975*n)-1]] if n else None,'undefined_draws':len(a)-n}
assert rate(0,0) is None and intervals([None,0.,1.])=={'interval':[0.,1.],'undefined_draws':1}
s.stamp('ratio_bootstrap_start'); rows=json.load(open(G/'rows.json')); groups={(r['block'],r['id']):r for r in rows}; blocks=sorted({r['block'] for r in rows}); strata=collections.defaultdict(list)
for i,b in enumerate(blocks):
 r=groups[b,'DICE24']; strata[r['language'],r['book']['id']].append(i)
rng=np.random.default_rng(702662); draws=np.array([np.concatenate([rng.choice(ix,len(ix),replace=True) for ix in strata.values()]) for _ in range(2000)])
# Integer multiplicity matrix guarantees the same paired block draws for every role and ratio.
w=np.zeros((len(draws),len(blocks)),dtype=np.int64)
for i,d in enumerate(draws): np.add.at(w[i],d,1)
result={}; checks=0
for role in s.ROLES:
 rr=[groups[b,role] for b in blocks]; arr=np.array([r['v'] for r in rr],dtype=np.int64); result[role]={}
 for kind in ('all','language','book','prototype'):
  def lab(r): return 'all' if kind=='all' else r['language'] if kind=='language' else str(r['book']['id']) if kind=='book' else r['language']+':'+str(r['replica'])
  for label in sorted({lab(r) for r in rr}):
   mask=np.array([lab(r)==label for r in rr],dtype=np.int64); vals=[]
   for lo,hi in s.BINS:
    data=arr[:,lo:hi,:,:].sum(axis=1); fields={}
    for col,name in enumerate(('unequal','equal')):
     den=w @ (data[:,col,0]*mask); num=w @ (data[:,col,1]*mask)
     rat=[rate(int(o),int(h)) for o,h in zip(den,num)]; fields[name]=intervals(rat)
     # Independent direct index expansion, for every draw and every reported ratio.
     for di,indices in enumerate(draws):
      use=indices[mask[indices].astype(bool)]; oo=int(data[use,col,0].sum()); hh=int(data[use,col,1].sum()); assert oo==den[di] and hh==num[di]; checks+=1
    vals.append(fields)
   result[role][kind+':'+label]=vals
s.dump(G/'rate_bootstrap.json',{'draws':2000,'seed':702662,'rates':result}); s.dump(s.P/'RATE_VALIDATION.json',{'ratio_draws_recomputed_independently':checks,'undefined_policy':'null, counted per cell','bootstrap_draws':2000,'zero_denominator_fixture':'PASS','route':'multiplicity weights versus explicit draw-index expansion, exact integer totals'});s.stamp('ratio_bootstrap_end'); print('ratio draws checked',checks)
