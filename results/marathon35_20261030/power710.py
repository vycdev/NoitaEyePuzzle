"""Whole per-arm owner decision, using actual saved-row arm_verdict on every draw."""
from analysis710 import *
import numpy as np

def run(samples=1000):
 clock('stage4_power_before');checkseal('PILOT_FREEZE.json');sel=load(D/'SELECTION.json');assert sel['status']=='SELECTED'
 t=load(D/'PILOT_CHECKPOINT.json');c=t['component_times'];nA=len(sel['chosen']);null_n=512
 per_source=c['source_seconds']/c['blocks'];per_original=c['original_seconds']/c['originals'];per_null=c['null_seconds']/c['nulls'];per_score=t['scoring_seconds']/t['packets']
 forecasts={}
 for n in (2048,4096,8192):
  d=dict(source=per_source*n,originals=per_original*n*(nA+1),nulls=per_null*null_n*(nA+1),scoring=per_score*(n*(nA+1)+null_n*(nA+1)),independent_validation=900,fixed=60)
  d['total_doubled']=2*sum(d.values());forecasts[str(n)]=d
 left=clock('stage4_main_forecast');fits=[n for n in(2048,4096,8192) if forecasts[str(n)]['total_doubled']<left-600];assert fits,'no main size fits time budget'
 n=max(fits);save('RUNTIME_FORECAST.json',dict(component_forecasts=forecasts,largest_fitting_n=n,remaining_research_seconds=left,power_allowance_seconds=600,all_components_doubled=True,delivery_reserve_seconds=RESERVE))
 seed=710090000;rng=np.random.default_rng(seed);reports=[];timing=time.monotonic()
 def make_rows(corners,E,shape,which):
  out=[]
  for i,(yes,e,z) in enumerate(zip(corners,E,shape)):
   R,J,M=(370,115,255) if e else (350,120,230) if z<.35 else (380,100,280) if z<.70 else (350,105,245)
   out.append(dict(id=which,trial=i,group_corner=bool(yes),E=bool(e),joint=bool(yes),R=R,J=J,M=M,S2=80,occupancy_1_4=.02,occupancy_5_8=.08))
  return out
 for coupling in ('independent','nested_positive','disjoint_negative'):
  passed=collections.Counter();flags=collections.Counter();zero=0
  for rep in range(samples):
   u=rng.random(n)
   if coupling=='independent':
    ac=u<.08;kc=rng.random(n)<.03;nc=rng.random(null_n)<.001;ae=ac&(rng.random(n)<.0025/.08);ke=kc&(rng.random(n)<.0015/.03)
   elif coupling=='nested_positive':
    ac=u<.08;kc=u<.03;nc=u[:null_n]<.001;ae=u<.0025;ke=u<.0015
   else:
    ac=u<.08;kc=u>.97;nc=u[:null_n]>.999;ae=u<.0025;ke=u>.9985
   av=make_rows(ac,ae,rng.random(n),'PAIR_CAGE');kv=make_rows(kc,ke,rng.random(n),'K0');nv=make_rows(nc,np.zeros(null_n,dtype=bool),rng.random(null_n),'PAIR_CAGE_NULL')
   v=arm_verdict(av,kv,nv);passed[v['verdict']]+=1
   for f,good in v['flags'].items():flags[f]+=bool(good)
   zero+=v['tests']['corner_vs_K0']['zero_discordance']
   if (rep+1)%250==0:clock('power_'+coupling+'_'+str(rep+1))
  k=passed['CANDIDATE'];reports.append(dict(coupling=coupling,n=n,null_n=null_n,samples=samples,successes=k,power=k/samples,exact95=cp(k,samples),verdict_counts=dict(passed),flag_counts=dict(flags),zero_discordance=zero))
 good=min(r['exact95'][0] for r in reports)>=.80
 save('POWER.json',dict(status='POWERED' if good else 'UNPOWERED_COHORT',seed=seed,n=n,null_n=null_n,reports=reports,seconds=time.monotonic()-timing,actual_consumer='analysis710.arm_verdict: every simulated score-row cohort, no surrogate or vectorized replacement',all_count_quantile_boundaries='Pre-natural FINALIZER_CONTROLS: C1..8192 all threshold-neighbor endpoints, C40/high1/high2/high3 andC100/high2/high3 actual finalizer cases; E>=3 and strictp<.01 boundaries.',planning=dict(arm_corner=.08,arm_E=.0025,K0_corner=.03,K0_E=.0015,null_corner=.001,S2=80,occupancy=[.02,.08],nonE_corner_coordinates=[[350,120,230],[380,100,280],[350,105,245]],E_coordinates=[370,115,255]),couplings='Independent whole-block categorical events; maximally nested arm/K0 corners andE plus nested null; mutually disjoint arm/K0 corners/E plus null inK0 tail. Shape categories condition onE and preserveR=J+M. Every source ID is shared withK0 and own512 null subset. Per-arm planning power, not a proof across all possible couplings, nor power at pilot observed3% corner rates. Both frozen arms use the same planning law, evaluated individually; no all-arms-fail conjunction.',minimum_rule='Minimum lower95% over stated couplings>=.80; otherwise main census still runs with UNPOWERED_COHORT.'))
 save('ALLOCATION.json',dict(n=n,null_n=null_n,chosen=sel['chosen'],power='POWERED' if good else 'UNPOWERED_COHORT',forecast=forecasts[str(n)],namespace=710200000,pilot_excluded=True))
 seal('MAIN_FREEZE.json');clock('stage4_power_checkpoint')
 print(json.dumps(load(D/'POWER.json'),indent=2))
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 1000)
