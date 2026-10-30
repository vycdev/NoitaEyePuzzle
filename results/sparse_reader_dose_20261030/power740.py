"""Conditional whole-rule power through the exact serialized production finalizer."""
import sys
sys.dont_write_bytecode=True
from common740 import *
from controls740 import fixture_row,coherent,primitives

def exact_paired_power(n,pa,pb,overlap,alpha):
 import numpy as np
 from scipy.stats import binom
 discord=pa+pb-2*overlap;qp=(pa-overlap)/discord
 probs=[];cuts=[]
 for d in range(n+1):
  k=int(binom.ppf(1-alpha,d,.5))+1
  while k>0 and binom.sf(k-2,d,.5)<alpha:k-=1
  while k<=d and binom.sf(k-1,d,.5)>=alpha:k+=1
  cuts.append(k);probs.append(float(binom.pmf(d,n,discord)*binom.sf(k-1,d,qp)))
 return {'power':math.fsum(probs),'n':n,'pa':pa,'pb':pb,'overlap':overlap,'alpha':alpha,'sum_over_all_discordance_counts':n+1,'cutoff_sha256':hashlib.sha256(json.dumps(cuts).encode()).hexdigest(),'formula':'sum_d Bin(n,pa+pb-2overlap)[d] * Pr(Bin(d,(pa-overlap)/(pa+pb-2overlap))>= exact_strict_binomial_cutoff(d))'}

def power(reps=40,control=False):
 import numpy as np
 rng=np.random.default_rng(740000109 if control else 740000110);t=time.monotonic();out={};digests={};target_dir=G/('power_rehearsal' if control else 'power');target_dir.mkdir(exist_ok=True)
 for coupling in ('independent','nested','disjoint'):
  for target,pi in [('EDGE_SURVIVES',.13),('EDGE_SHRINKS',.06)]:
   counts=collections.Counter();audited=0;hashes=[]
   for rep in range(reps):
    n=1024;u=rng.random(n)
    if coupling=='independent':values={'K0':u<.03,'R_6_3':rng.random(n)<.15,'IRREG_R6_3':rng.random(n)<pi};null=rng.random(n)<.01
    elif coupling=='nested':values={'K0':u<.03,'R_6_3':u<.15,'IRREG_R6_3':u<pi};null=u<.01
    else:values={'K0':u<.03,'IRREG_R6_3':(u>=.03)&(u<.03+pi),'R_6_3':(u>=.03+pi)&(u<.18+pi)};null=(u>=.18+pi)&(u<.19+pi)
    J=rng.integers(20,61,n);rows=[]
    for i in range(n):
     for a in ARMS[:3]:rows.append(fixture_row(i,a,bool(values[a][i]),a!='R_6_3',J=int(J[i])))
     if i<512:
      for a in ARMS[:3]:rows.append(fixture_row(i,a+'_NULL',bool(null[i]),True,J=int(J[i])))
    audited+=coherent(rows);payload=json.loads(json.dumps(rows,separators=(',',':')));z=finalize(payload,primitives(power_lower=1.));md=markdown(z);assert md.startswith(z['verdict']);counts[z['verdict']]+=1;hashes.append(hashlib.sha256(md.encode()).hexdigest())
    if rep==reps-1:save(coupling+'_'+target+'.json',z,target_dir);(target_dir/(coupling+'_'+target+'.md')).write_text(md)
   hits=counts[target];lo=cp(hits,reps)[0];out[coupling+'/'+target]={'success':hits,'replicates':reps,'power':hits/reps,'exact95':cp(hits,reps),'distribution':dict(counts),'coherence_audited_rows':audited};digests[coupling+'/'+target]=hashlib.sha256(json.dumps(hashes).encode()).hexdigest()
   print(json.dumps({'power_scenario':coupling+'/'+target,**out[coupling+'/'+target]}),flush=True)
 upper={c+'/'+target:exact_paired_power(1024,pi,.03,pi*.03 if c=='independent' else .03 if c=='nested' else 0.,.01) for c in ('independent','nested','disjoint') for target,pi in [('EDGE_SURVIVES',.13),('EDGE_SHRINKS',.06)]}
 exact_cap=min(v['power'] for v in upper.values());mc_lower=min(v['exact95'][0] for v in out.values())
 result={'qualification_power_lower':min(exact_cap,mc_lower),'exact_necessary_test_upper_bounds':upper,'exact_upper_min':exact_cap,'n':1024,'null_n':512,'planning_rates':{'parent':.15,'primary':.13,'split_primary':.06,'K0':.03,'own_null':.01},'scenarios':out,'lower95_min':min(v['exact95'][0] for v in out.values()),'passes80':min(exact_cap,mc_lower)>=.8,'through_real_serialized_finalizer_and_renderer':True,'seconds':time.monotonic()-t,'seed':740000109 if control else 740000110,'renderer_hash_chains':digests,'count_boundaries':'COUNT_BOUNDARIES.json: every n<=1024 discordance cutoff and all feasible half-excess pairs','quantile_boundaries':'CONTROLS.json: J differences -11,-10,0,10,11; median at half count uses arithmetic midpoint','couplings':'Independent arm uniforms; maximal nested corners from shared uniform; mutually disjoint K0/primary/parent/null categories from shared uniform. Same null vector for report-only baseline nulls. Paired original1024, paired null subset first512.','nuisance_completion':'PrimaryOmega exactly5/11 inside; parentOmega5/130 outside; shared per-block discreteJuniform20..60 for parent/primary ensures identical sample medians. Other primitive fixtures yield actualC5 from Bernoulli hits. Conditional power, no distribution-free guarantee for unknown Omega/J/source behavior.'}
 save('POWER_REHEARSAL.json' if control else 'POWER.json',result);return result
if __name__=='__main__':power(int(sys.argv[1]) if len(sys.argv)>1 else 40,'control' in sys.argv)
