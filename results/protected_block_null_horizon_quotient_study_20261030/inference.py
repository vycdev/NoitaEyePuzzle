"""Frozen nine-endpoint paired reducer with shared stratified whole-group resamples."""
import math,random,hashlib,statistics
from fractions import Fraction as F
import numpy as np
from counters import FLOORS
NAMES=['S2','E8']+list(FLOORS)+['joint'];ALPHA=.05/len(NAMES)
MEANINGFUL=dict(S2=8,E8=.08,**{k:.25 for k in list(FLOORS)+['joint']})

def vector(row):
 m=row['measurement'];return [m['S2'],m['E8']]+[int(m['hits'][k]) for k in FLOORS]+[int(m['joint'])]
def signflip(d):
 if any(x is None for x in d):return None
 if not d:return None
 x=np.array([0.])
 for a in d:x=np.concatenate((x+a,x-a))
 return float(np.mean(np.abs(x)>=abs(sum(d))-1e-12))
def interval(v):
 a=sorted(x for x in v if x is not None)
 if not a:return [None,None]
 return [a[int(.025*(len(a)-1))],a[math.ceil(.975*(len(a)-1))]]
def reduce(groups,tag=506210000,forced_verdict=None):
 ids=[g['trial'] for g in groups]
 if len(set(ids))!=len(ids):raise ValueError('duplicate groups')
 if any(any(r['status']!='OK' for r in g['rows']) for g in groups):return dict(verdict='UNKNOWN',groups=len(groups),reason='completion cap; no endpoint substitution')
 langs={k:[i for i,g in enumerate(groups) if g['language']==k] for k in ('en','fi')}
 if not all(langs.values()):raise ValueError('language quota')
 values=[]
 for g in groups:
  a,b=map(vector,g['rows']);values.append([y-x if x is not None and y is not None else None for x,y in zip(a,b)])
 seed=int.from_bytes(hashlib.sha256(str(tag).encode()).digest(),'big');r=random.Random(seed)
 draws={k:[] for k in NAMES};undefined={k:0 for k in NAMES}
 for _ in range(4000):
  selected=[r.choice(langs[l]) for l in ('en','fi') for j in langs[l]]
  for j,k in enumerate(NAMES):
   vs=[values[i][j] for i in selected];a=None if any(v is None for v in vs) else sum(vs)/len(vs);draws[k].append(a);undefined[k]+=a is None
 endpoints={}
 for j,k in enumerate(NAMES):
  d=[v[j] for v in values];defined=[v for v in d if v is not None]
  endpoints[k]=dict(mean_difference=None if len(defined)!=len(d) else statistics.mean(d),defined_groups=len(defined),undefined_groups=len(d)-len(defined),interval95=interval(draws[k]),undefined_bootstrap_draws=undefined[k],signflip_p=signflip(d),per_language={l:dict(n=len(ix),differences=[d[i] for i in ix],mean=None if any(d[i] is None for i in ix) else statistics.mean(d[i] for i in ix)) for l,ix in langs.items()})
 sensitive=any(e['signflip_p'] is not None and e['signflip_p']<=ALPHA for e in endpoints.values())
 verdict='HORIZON_SENSITIVE' if sensitive else 'NO_DETECTED_HORIZON_EFFECT'
 if forced_verdict is not None:verdict=forced_verdict
 return dict(verdict=verdict,groups=len(groups),tag=tag,resamples=4000,shared_indices=True,stratified=True,alpha_family=.05,alpha_endpoint=ALPHA,endpoints=endpoints)

def floor_power(p,n=16):
 threshold=next(k for k in range(n+1) if 2*2**(-k)<=ALPHA)
 return sum(math.comb(n,k)*p**k*(1-p)**(n-k) for k in range(threshold,n+1)),threshold

def pilot_power(groups):
 zcrit=statistics.NormalDist().inv_cdf(1-ALPHA/2);z80=statistics.NormalDist().inv_cdf(.8);out={}
 for j,k in enumerate(NAMES):
  d=[];strata=[]
  for l in ('en','fi'):
   vals=[]
   for g in groups:
    if g['language']!=l:continue
    a,b=map(vector,g['rows']);v=None if a[j] is None or b[j] is None else b[j]-a[j];vals.append(v)
   strata.append(vals);d+=vals
  if any(x is None for x in d):out[k]=dict(status='UNDEFINED',detectable80=None);continue
  sd=math.sqrt(sum(statistics.variance(v) for v in strata)/2)
  mde=(zcrit+z80)*sd/4
  out[k]=dict(status='FINITE',pilot_differences=d,within_language_sd=sd,detectable80_normal_working=mde,meaningful=MEANINGFUL[k])
 p,threshold=floor_power(.25);lo=0.;hi=1.
 for _ in range(60):
  mid=(lo+hi)/2
  if floor_power(mid)[0]<.8:lo=mid
  else:hi=mid
 rate_mde=hi
 # Binary rare one-direction alternatives are discreteness-limited even with perfect monotonicity.
 rate_pass=p>=.8
 continuous_pass=all(out[k].get('detectable80_normal_working',math.inf)<=MEANINGFUL[k] for k in ('S2','E8'))
 return dict(verdict='PASS' if rate_pass and continuous_pass else 'UNPOWERED',endpoints=out,floor_model='prespecified iid monotone discordance Bernoulli(p), no opposite-direction changes; conditional working power, not population guarantee',rate_change_meaningful=.25,rate_power=p,required_discordances=threshold,detectable80_rate=rate_mde,continuous_pass=continuous_pass,rate_pass=rate_pass,pilot_n=len(groups),planned_n=16)

def prose(result):
 lines=[f"Verdict: {result['verdict']}. Groups: {result['groups']}."]
 for k in NAMES:
  if k not in result.get('endpoints',{}):continue
  e=result['endpoints'][k];lines.append(f"{k}: difference={e['mean_difference']}; interval95={e['interval95']}; p={e['signflip_p']}; undefined resamples={e['undefined_bootstrap_draws']}.")
 return '\n'.join(lines)+'\n'
