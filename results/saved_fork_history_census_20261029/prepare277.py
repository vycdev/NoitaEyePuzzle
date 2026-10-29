#!/usr/bin/env python3
"""Step 277 partial preflight: selection authentication and synthetic pair fixtures only."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json,hashlib,itertools,collections,time
from pathlib import Path
import numpy as np
from scipy.stats import beta
R=Path(__file__).parent
pins=json.load(open('results/saved_lag_hump_census_20261029/SELECTION_PINS.json'))
inv=json.load(open('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/COHORT_INVENTORY.json'))

def direct(c1,c2,p1,p2):
 n=min(map(len,(c1,c2,p1,p2))); dc=next((i for i in range(min(len(c1),len(c2))) if c1[i]!=c2[i]),None); dp=next((i for i in range(min(len(p1),len(p2))) if p1[i]!=p2[i]),None)
 if dc is None: return ('no_fork',dp)
 if dc==0:return ('no_prefix',dp)
 if dc>=n:return ('missing_plain',dp)
 a=min(64,n-dc-1); bits=[int(p1[dc+i]!=p2[dc+i]) for i in range(1,a+1)]; cs=[int(c1[dc+i]==c2[dc+i]) for i in range(1,a+1)]
 return (dc,dp,a,int(p1[dc]!=p2[dc]),tuple(sum(bits[:k]) if a>=k else None for k in (4,8,16,32)),tuple((sum(bits[l-1:min(u,a)]),max(0,min(u,a)-l+1),sum(cs[l-1:min(u,a)])) for l,u in ((1,4),(5,8),(9,16),(17,32),(33,64))))

def stream(c1,c2,p1,p2):
 cend=min(len(c1),len(c2)); pend=min(len(p1),len(p2)); dc=next((j for j in range(cend) if c1[j]!=c2[j]),None); dp=next((j for j in range(pend) if p1[j]!=p2[j]),None)
 if dc is None:return ('no_fork',dp)
 if dc==0:return ('no_prefix',dp)
 if dc>=pend:return ('missing_plain',dp)
 end=min(cend,pend); pref=[0]; groups=[[0,0,0] for _ in range(5)]
 for t in range(dc+1,min(end,dc+65)):
  lag=t-dc; ix=next(i for i,u in enumerate((4,8,16,32,64)) if lag<=u); z=int(p1[t]!=p2[t]); pref.append(pref[-1]+z); groups[ix][0]+=z;groups[ix][1]+=1;groups[ix][2]+=int(c1[t]==c2[t])
 return (dc,dp,len(pref)-1,int(p1[dc]!=p2[dc]),tuple(pref[k] if k<len(pref) else None for k in (4,8,16,32)),tuple(map(tuple,groups)))

# Explicitly exhaust all binary pairs through length five with both clock choices.
strings=[x for n in range(6) for x in itertools.product(range(2),repeat=n)]
checks=0
for a,b in itertools.product(strings,repeat=2):
 for c,d in ((a,b),(b,a),(a,a),((),a)):
  assert direct(a,b,c,d)==stream(a,b,c,d);checks+=1
# Boundary and independently varied strings.
rng=np.random.default_rng(277000000)
for _ in range(20000):
 seq=[rng.integers(0,4,size=int(rng.integers(0,90))).tolist() for _ in range(4)]
 assert direct(*seq)==stream(*seq);checks+=1
# Explicit pair-string plants use shared prefix, forced fork, variable independent tails.
def stringpair(late):
 d=int(rng.integers(2,8)); n=int(rng.integers(33,48)); x=rng.integers(0,4,size=d+n+1).tolist(); y=x[:d]+[int((x[d]+1+rng.integers(0,3))%4)]
 for j in range(1,n+1):
  prob=.75 if j<=8 else late
  y.append(int((x[d+j]+1+rng.integers(0,3))%4) if rng.random()<prob else x[d+j])
 return x,y
for _ in range(512):
 a,b=stringpair(.05);x=direct(a,b,a,b);assert x==stream(a,b,a,b) and x[2]>=32
# Count-law replicate draws; same Bernoulli law as fixtures, independent pairs and arms.
power={}
for n in (128,256):
 hit=null=0
 for rep in range(2048):
  early1=rng.binomial(8,.75,n);early2=rng.binomial(8,.75,n)
  plant=early1+rng.binomial(24,.05,n); base=early2+rng.binomial(24,.75,n)
  hit+=float(np.mean(base)-np.mean(plant))>=8
  a=rng.binomial(32,.75,n);b=rng.binomial(32,.75,n);null+=float(np.mean(a)-np.mean(b))>=8
 power[str(n)]={'success':hit,'trials':2048,'one_sided_lower':float(beta.ppf(.05,hit,2048-hit+1)) if hit else 0,'matched_null':null,'pass':hit/2048>=.8 and (float(beta.ppf(.05,hit,2048-hit+1)) if hit else 0)>=.8}
# Match the inventory by source, phase, arm, control and trial. No pair scoring here.
source_paths={Path(x['path']).parts[-3]:x['path'] for x in pins if x['role'] in ('original saved input','166 exact original saved input')}
selected={x['cohort']:[] for x in inv}
for ent in inv:
 name=next((v for k,v in source_paths.items() if k.startswith(ent['source']+'_20261029')),None)
 if ent['source']=='marathon13':name=next(x['path'] for x in pins if 'marathon13_20261029/generated/'+ent['stage']+'_packets' in x['path'])
 if name is None:raise RuntimeError(ent['cohort'])
 trials=set(ent['trials'])
 for line in open(name):
  q=json.loads(line)
  if q['trial'] in trials and q['id']==ent['arm'] and q.get('control')==ent['control']:
   selected[ent['cohort']].append((q['trial'],q['language']))
 assert len(selected[ent['cohort']])==ent['n'] and len(set(selected[ent['cohort']]))==ent['n'], ent['cohort']
v2=[]
for line in open(pins[-1]['path']):
 q=json.loads(line)
 if q['stage']=='main_v2' and q['id']=='TB3':v2.append((q['trial'],q['language']))
assert len(v2)==256 and len(set(v2))==256
checksums=[]
for x in pins:
 p=Path(x['path']);h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==x['sha256'] and p.stat().st_size==x['bytes'];checksums.append({'path':str(p),'bytes':p.stat().st_size,'sha256':h})
out={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'input_pins':checksums,'selection':{k:{'n':len(v),'languages':dict(collections.Counter(y for x,y in v))} for k,v in selected.items()},'v2_n':len(v2),'v2_languages':dict(collections.Counter(y for x,y in v2)),'pair_counter_checks':checks,'explicit_late_pair_controls':512,'power':power,'status':'PARTIAL: historical scorer exposed before seal; no full census'}
(R/'PREPARATION.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({'selected':sum(map(len,selected.values()))+len(v2),'cohorts':len(selected)+1,'counter_checks':checks,'power':power},indent=2))
