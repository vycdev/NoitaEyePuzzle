from reduce751 import *
from scipy.optimize import brentq

def score_at(w,l,n,d):
 A=w+l+(w-l)*d;B=(w-l)*d-(n-w-l)*d*d;disc=max(0,A*A-4*n*B);roots=[(A+math.sqrt(disc))/(2*n),(A-math.sqrt(disc))/(2*n),abs(d),1.]
 def ll(s):
  if s<abs(d)-1e-12 or s>1+1e-12:return -math.inf
  return sum(c*math.log(max(p,1e-300)) for c,p in zip([w,l,n-w-l],[(s+d)/2,(s-d)/2,1-s]) if c)
 s=max(roots,key=ll);return ((w-l)/n-d)*math.sqrt(n/max(s-d*d,1e-15))
def hold_fast(w,l,n):
 obs=(w-l)/n
 return brentq(lambda d:score_at(w,l,n,d)-1.6448536269514722,-.999999,min(obs,.999999)-1e-12)
def necessary(n):return {'n':n,'minimum_all_favorable_discordances':7,'minimum_possible_p':f'2^-{n}','strict_p_lt_01_reachable':n>=7}
def exact_hold_power(n,q,effect):
 # Sum exact finite Binomial discordance and conditional win distributions.
 pwin=(q+effect)/(2*q);answer=0.;thresholds=[]
 for d in range(n+1):
  lo,hi=0,d+1
  while lo<hi:
   w=(lo+hi)//2
   if score_at(w,d-w,n,-.02)>=1.6448536269514722:hi=w
   else:lo=w+1
  threshold=lo;answer+=float(binom.pmf(d,n,q))*float(binom.sf(threshold-1,d,pwin));thresholds.append(threshold)
 return {'n':n,'discordance_probability':q,'true_difference':effect,'exact_finite_power':answer,'threshold_hash':digest(thresholds)}

def whole_power(rs,n,reps=2000,seed=751290000):
 rs=[augment(r) for r in rs if not r['id'].endswith('_NULL')];by={(r['trial'],r['id']):r for r in rs};arms=[a for a in ARMS if any(r['id']==a for r in rs)];ts=sorted(t for t,a in by if a=='K0');rng=np.random.default_rng(seed);out=collections.Counter()
 strata=[[t for t in ts if by[t,'K0']['language']==lang] for lang in ['en','fi']];plan=[rng.integers(0,len(v),size=(reps,n//2)) for v in strata]
 for rep in range(reps):
  trials=[v[j] for v,ix in zip(strata,plan) for j in ix[rep]];sample={a:[by[t,a] for t in trials if (t,a) in by] for a in arms};z={'groups':{},'comparisons':{}}
  for arm,v in sample.items():
   z['groups'][arm+'/all']={'scalar':{'total':{'mean':statistics.mean(r['total'] for r in v)}},'Omega_rule':omega(v)}
   if arm=='K0':continue
   pairs=[(r,by[r['trial'],'K0']) for r in v];w=sum(r['C5'] and not b['C5'] for r,b in pairs);l=sum(b['C5'] and not r['C5'] for r,b in pairs)
   z['comparisons'][arm+':K0/all']={'hold_lower95':hold_fast(w,l,len(pairs)),'paired_J':{'median':statistics.median(r['J']-b['J'] for r,b in pairs)}}
  state=dict(controls_done=True,logic_repairs=0,complete=True,numeric_fault=False,instrument=True,powered=True,two_sided_run=False);label=finalizer(z,state)['replication'];out[label]+=1
 return {'resamples':reps,'allocation':n,'seed':seed,'labels':dict(out),'rates':{k:v/reps for k,v in out.items()},'scope':'whole paired source-block planning conditional on instrument and controls; actual finalizer, total/J/Omega/hold gates included; not80% gate'}

def compute(pilot_rows,n=1024):
 clock('stage2_power_before');from scipy.stats import binomtest
 save('NECESSARY_CAPS.json',{'pilot':necessary(128),'main':necessary(n),'main_null':necessary(n//2),'binding':'No branch is structurally unreachable at allocation; no rare count threshold binds.'})
 # Analytic constrained-score implementation is checked against the real inversion.
 check=[]
 for w,l in [(0,0),(54,32),(62,32),(40,40),(10,45),(1,0)]:
  a=hold([1]*w+[0]*(1024-w),[0]*w+[1]*l+[0]*(1024-w-l));b=hold_fast(w,l,1024);assert abs(a-b)<1e-7,(w,l,a,b);check.append([w,l,a,b])
 saved=[json.loads(l) for l in open(G/'saved_recount.jsonl')]
 exact=[exact_hold_power(n,94/1024,0),exact_hold_power(n,86/1024,22/1024),exact_hold_power(n,94/1024,30/1024)]
 out={'hold_exact':exact,'score_implementation_checks':check,'pilot_rates':whole_power(pilot_rows,n,seed=751290000),'748_rates':whole_power(saved,n,seed=751291000),'powered':True,'binding':'necessary allocation feasibility only; no rare-event count gate. Whole-rule power estimates are descriptive.'};save('POWER.json',out);clock('stage2_power_complete');return out
