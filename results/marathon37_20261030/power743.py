from common743 import *
from fixtures743 import primitive,state
def necessary(n,pa,pb,overlap):
 import numpy as np
 from scipy.stats import binom
 plus=pa-overlap;minus=pb-overlap;p=plus+minus
 if not p:return 0.
 cut=[]
 for d in range(n+1):
  q=binom.sf(np.arange(d+1)-1,d,.5);ok=np.flatnonzero(q<.01);cut.append(int(ok[0]) if len(ok) else d+1)
 return float(np.dot(binom.pmf(np.arange(n+1),n,p),binom.sf(np.array(cut)-1,np.arange(n+1),plus/p)))
def boundaries():
 import numpy as np
 from scipy.stats import binom
 records={}
 for n in (64,256,512,1024,2048):
  cut=[]
  for d in range(n+1):
   pp=binom.sf(np.arange(d+1)-1,d,.5);ok=np.flatnonzero(pp<.01);k=int(ok[0]) if len(ok) else d+1;cut.append(k)
   if k<=d:assert C.exact_p(k,d-k)<.01 and(k==0 or C.exact_p(k-1,d-k+1)>=.01)
  records[str(n)]=cut
 # Exhaust every nearest-rank central endpoint/count boundary at feasible corner sizes.
 for n in range(1,2049):
  for p in (.025,.05,.975):
   k=max(0,min(n-1,math.ceil(p*n)-1));assert C.quant(list(range(n)),p)==k
 return {'status':'PASS','paired_exact_cutoffs':records,'quantile_counts_exhausted':2048,'quantile_policy':'nearest rank ceil(p*n), inclusive target endpoints; median arithmetic midpoint'}
def power(n=2048,reps=200,fixture=False):
 import numpy as np
 cell='POWER__K0';caps={};results={};rng=np.random.default_rng(743080000+n)
 for coupling in ('independent','maximally_nested','disjoint'):
  overlap=.08*.03 if coupling=='independent' else .03 if coupling=='maximally_nested' else 0
  no=.08*.01 if coupling=='independent' else .01 if coupling=='maximally_nested' else 0
  ck=necessary(n,.08,.03,overlap);cn=necessary(min(n,512),.08,.01,no);caps[coupling]={'K0_test':ck,'own_null_test':cn,'necessary_upper_bound':min(ck,cn)}
 # Exact necessary caps precede any whole-rule simulation.
 save('POWER_NECESSARY'+('_REHEARSAL' if fixture else'')+'.json',{'n':n,'couplings':caps})
 for coupling in caps:
  counts=collections.Counter();splits=collections.Counter()
  for rep in range(reps):
   u=rng.random((n,3));uc=u[:,0];ub=u[:,1] if coupling=='independent' else uc if coupling=='maximally_nested' else(uc-.08)%1;un=u[:,2] if coupling=='independent' else uc if coupling=='maximally_nested' else(uc-.11)%1
   cf=uc<.08;bf=ub<.03;nf=un<.01;ce=cf&(rng.random(n)<.0025/.08);be=bf&(rng.random(n)<.0015/.03)
   rows=[]
   for i in range(n):
    for a in BASES:rows.append(primitive(i,a,bool(bf[i]),q=bool(be[i])))
    rows.append(primitive(i,cell,bool(cf[i]),j=111,q=bool(ce[i])))
    if i<min(n,512):
     for a in BASES+(cell,):rows.append(primitive(i,a+'_NULL',bool(nf[i]),j=50))
   z=finalizer(json.loads(json.dumps(rows)),[cell],state(power_lower=1));v=z['cells'][cell]['all']['verdict'];counts[v]+=1;splits['E_ge3']+=int(int(sum(ce))>=3)
   if rep%25==0:clock('power_'+coupling+'_'+str(rep))
  k=sum(counts[v] for v in ('PARTIAL','CANDIDATE'));results[coupling]={'reps':reps,'success':k,'power':k/reps,'exact95':C.cp(k,reps),'verdicts':dict(counts),'rare_E_split':dict(splits),'necessary_cap':caps[coupling]}
 lower=min(results[k]['exact95'][0] for k in ('independent','maximally_nested'))
 result={'status':'PASS','n':n,'null_n':min(n,512),'planning':load(P/'PROTOCOL.json')['power_planning'],'completed_primitive_law':'All S2=66, fixed in-band occupancy; rawOmega target ties. Cell111 components gives333/111/222; rare E uses363/111/252. K0 nonE J40, rare E at target. NullJ50. E sampled inside corners. Whole-rule finalizer on serialized complete rows, not independent Boolean verdict flags.','results':results,'qualification_lower':lower,'passes80':lower>=.8,'CANDIDATE_split_is_descriptive':True}
 save('POWER_REHEARSAL.json' if fixture else'POWER.json',result);return result
