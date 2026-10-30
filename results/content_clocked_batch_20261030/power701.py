"""Simulated rows pass through the real frozen finalizer, never a surrogate."""
from analysis701 import *
import numpy as np

def simrows(a,n,null_n,rng,planning=True):
 exa=rng.random(n)<.003;exk=rng.random(n)<.0002;exn=rng.random(null_n)<.0002
 # At-K0 joints/corners and map locations, as requested, are identically paired.
 joint=rng.random(n)<.46;corner=(rng.random(n)<(.03/.46))&joint
 out=[]
 for t in range(n):
  for id,ex in [('K0',exk[t]),(a,exa[t])]+([(a+'_NULL',exn[t])] if t<null_n else []):
   out.append(dict(id=id,trial=t,language='en' if t%2==0 else 'fi',joint=bool(joint[t]),group_corner=bool(corner[t]),exact_mask=bool(ex),run13=bool(ex),doubles=0,J=60,A=int(ex)))
 return out

def boundaries(a):
 cases=[]
 def make(n,exact,joints,Jdiff):
  out=[]
  for t in range(n):
   for id in ('K0',a,a+'_NULL'):
    out.append(dict(id=id,trial=t,language='en' if t%2==0 else 'fi',joint=t<(joints if id==a else n//2),group_corner=False,exact_mask=t<exact and id==a,run13=False,doubles=0,J=60+(Jdiff[t] if id==a else 0),A=int(t<2)))
  return out
 for ex in range(13):
  r=make(64,ex,32,[0]*64);v=finalizer(r,[a])['all']['verdict'];want='MASK_CANDIDATE' if ex>=8 else 'MASK_PARTIAL' if ex>=6 else 'NONE';assert v==want,(ex,v,want);cases.append(('count',ex,v))
 for j in range(21):
  r=make(20,8,j,[0]*20);v=finalizer(r,[a])['all']['verdict'];want='MASK_CANDIDATE' if j>=9 else 'MASK_MAP_LOSS';assert v==want,(j,v,want);cases.append(('joint5point',j,v))
 # Full grid over median gates includes even half-step boundaries. This tests
 # the actual row consumer; the independent oracle sorts the paired differences.
 medcases=0
 for ds in itertools.product((-11,-10,-9),repeat=8):
  r=make(8,8,4,ds);z=finalizer(r,[a])['all'];s=sorted(ds);median=(s[3]+s[4])/2
  assert z['arms'][a]['meta']['paired_median_J']==median
  # Literal ordered rule: PARTIAL does not itself require J>=-10.
  want='MASK_CANDIDATE' if median>=-10 else 'MASK_PARTIAL';assert z['verdict']==want,(ds,z['verdict'],want);medcases+=1
 return dict(status='PASS',count_and_joint_cases=cases,median_grid_cases=medcases,small_quantile_grid=load(D/'FINALIZER_CONTROLS.json')['quantile_boundary_cases'],nearest_rank_not_used_for_verdict_bands=True,actual_finalizer_called=True,partial_J_order='As written, PARTIAL has joint/corner requirements but no additional J gate; candidate requires it. MAP_LOSS is reached after PARTIAL in the stated first-match order.')

def power(n=4096,null_n=1024,draws=1000):
 clock('stage3_power_before');kept=load(D/'SELECTION.json')['kept'];assert kept
 save('POWER_PROTOCOL.json',dict(n=n,null_n=null_n,draws=draws,seed=701180000,success='MASK_CANDIDATE (conservative primary full success); every verdict probability also reported',rates=dict(arm_exact=.003,K0_exact=.0002,null_exact=.0002),paired_joint_corner_map='Identical arm/K0 whole-group joints .46, corner .03 subset joint, J60; unshared exact events independent; run13=exact. A is at least the compatible exact mask indicator.',source_scope='Planning alternative is conditional on a source that supplies mask-compatible forks; not the observed A=0 pilot source.',gate='Power >=.80 for full candidate; if below, main is descriptive and cannot receive positive weight',actual_finalizer='analysis701.finalizer on serialized simulation rows',median_grid='all3^8 differences -11,-10,-9; count/joint thresholds checked first'))
 save('POWER_BOUNDARIES.json',boundaries(kept[0]));rng=np.random.default_rng(701180000);results={};t0=time.monotonic()
 for a in kept:
  hist=collections.Counter()
  for i in range(draws):
   rs=simrows(a,n,null_n,rng);v=finalizer(rs,[a])['all']['verdict'];hist[v]+=1
   if (i+1)%100==0:print('power',a,i+1,dict(hist),flush=True)
  wins=hist['MASK_CANDIDATE'];results[a]=dict(draws=draws,verdict_counts=dict(hist),candidate_power=wins/draws,monte_carlo_exact95=cp(wins,draws),positive_union_power=sum(hist[x] for x in ('MASK_CANDIDATE','MASK_PARTIAL'))/draws)
 z=dict(status='PASS' if all(x['candidate_power']>=.80 for x in results.values()) else 'DESCRIPTIVE_ONLY',n=n,null_n=null_n,results=results,elapsed_seconds=time.monotonic()-t0,simulation_uses_actual_finalizer=True,whole_groups=True);save('POWER.json',z);clock('stage3_power_checkpoint');return z
if __name__=='__main__':power(*map(int,sys.argv[1:]))
