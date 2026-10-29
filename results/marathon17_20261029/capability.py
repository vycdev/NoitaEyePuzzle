"""Frozen saved-packet paired-noise planning; no new cipher group draw."""
from common import *
import stats
import numpy as np
from scipy.stats import beta,binom
B=4096;SEED=238900001
SAVED=Path('/Users/vycdev/code/NoitaEyePuzzle/results')
SOURCES=[('BC4','joint_corner_encoder_20261029','DP2-S0','TB3-S0'),('SG4','joint_corner_encoder_20261029','GX-S0','TB3-S0'),('LR4','marathon16_20261029','DP2','TB3')]

def matrix_holm(ps):
 order=np.argsort(ps,axis=1,kind='stable');ordered=np.take_along_axis(ps,order,axis=1);adjust=np.minimum(1,np.maximum.accumulate(ordered*np.array([3,2,1]),axis=1));out=np.empty_like(ps);np.put_along_axis(out,order,adjust,axis=1);return out

def sign_ps(diff):
 pos=(diff>1e-12).sum(axis=1);neg=(diff< -1e-12).sum(axis=1);non=pos+neg
 return binom.sf(pos-1,non,.5),pos,neg

def get_saved():
 groups={};floors={};pins=[];checks=[]
 for arm,folder,ca,ref in SOURCES:
  p=SAVED/folder/'generated/pilot_scores.jsonl';manifest=ROOT/'results'/folder/'GENERATED_MANIFEST.json';got=pin(p);want=next(x for x in json.loads(manifest.read_text())['files'] if x['path']==str(p))
  assert all(got[k]==want[k] for k in ['bytes','sha256']);pins += [got,pin(manifest)]
  ss=rows(p);by={(s['id'],s['trial']):s for s in ss if not s['control']};tt=sorted(t for a,t in by if a==ca);assert len(tt)==32
  a=np.array([[by[ref,t]['S2'],by[ref,t]['E8'],by[ca,t]['S2'],by[ca,t]['E8'],sum(by[ca,t]['bin_opportunities'][:2]),sum(by[ca,t]['bin_opportunities'][2:4]),int(by[ref,t]['language']=='fi')] for t in tt],float)
  assert np.isfinite(a).all();assert (a[:,0]>0).all();groups[arm]=a
  floors[arm]=stats.paired_shift([float(v) for v in a[:,1]-a[:,3]]);floors[arm].update(proxy=ca,reference=ref,source=str(p),planned_arm_not_measured=True)
  checks.append(dict(arm=arm,proxy=ca,n=32,mean_reference_minus_proxy_E8=float((a[:,1]-a[:,3]).mean()),mean_proxy_minus_reference_S2=float((a[:,2]-a[:,0]).mean()),S2_addition=15-float((a[:,2]-a[:,0]).mean()),candidate_E8_addition=float((a[:,1]-a[:,3]).mean())-.10,paired_noise_scope='actual saved original/no-control contrast; shared trials for first2 proxies'))
 return groups,floors,pins,checks

def run():
 clock('Stage2 before frozen capability n32 then conditional n64')
 plan=dict(seed=SEED,replications=B,sample_sizes=[32,64],targets=dict(E8_reference_minus_candidate=.10,S2_candidate_minus_reference=15),test='actual inclusive sign with tolerance1e-12, Holm3; S2 sign diagnostic only',power_rule='each arm joint lower95 ClopperPearson>=.80',resampling='balanced16/16 or32/32 EN/FI; shared index for saved229 DP2/GX; independent214 DP2',centering='add candidateE8=mean(saved refE8-candidateE8)-.1; add candidateS2=15-mean(saved candidateS2-refS2), stochastic integer counts; early count stochastic rounding; no clipping',frozen_before_power_utc=dt.datetime.now(dt.timezone.utc).isoformat(),capability_code_pin=pin(__file__),theory_pin=pin(OUT/'theory.md'),preliminary_preview='Continuous centered-noise calculations inspected before this exact count-level plan; explicitly preserved. No fresh data or model selection occurred.')
 save('CAPABILITY_PLAN.json',plan);groups,floors,pins,centering=get_saved();save('SAVED_PINS.json',dict(status='PASS',pins=pins))
 # Reproduce and retain the preliminary planning preview, never call it pilot.
 preview={}
 for arm,a in groups.items():
  res=np.column_stack([a[:,1]-a[:,3],a[:,2]-a[:,0]]);res-=res.mean(axis=0);pp={}
  for n in [32,64]:
   ix=np.random.default_rng(238900000).integers(0,32,size=(B,n));d=res[ix]+[.10,15];wins=(d>1e-12).sum(axis=1);ps=binom.sf(wins-1,n,.5);q=ps<(.01/3);pp[str(n)]=dict(single_arm_Bonf3_E8_power=float(q[:,0].mean()),single_arm_Bonf3_S2_power=float(q[:,1].mean()),joint_power=float(q.all(axis=1).mean()))
  preview[arm]=pp
 save('PLANNING_PREVIEW.json',dict(status='DISCLOSED PRELIMINARY SAVED-DATA PLANNING',replications=B,seed=238900000,continuous_contrasts_not_physical_packets=True,not_binding=True,no_fresh_draw=True,arms=preview))
 by_n={};chosen=None
 for n in [32,64]:
  r=np.random.default_rng(SEED+n);ix={}
  for name in ['BC4','LR4']:
   a=groups[name];en=np.where(a[:,6]==0)[0];fi=np.where(a[:,6]==1)[0];assert len(en)==len(fi)==16
   ix[name]=np.column_stack([r.choice(en,(B,n//2)),r.choice(fi,(B,n//2))]);ix[name]=ix[name].reshape(B,2,n//2).transpose(0,2,1).reshape(B,n)
  ix['SG4']=ix['BC4'];psE=[];psS=[];diffE=[];diffS=[];candidateS=[];opchecks=[]
  for arm in ARMS:
   base=groups[arm];a=base[ix[arm]];sadd=15-float((base[:,2]-base[:,0]).mean());eadd=float((base[:,1]-base[:,3]).mean())-.1
   assert np.all((base[:,3]+eadd>=0)&(base[:,3]+eadd<=1))
   newS=a[:,:,2]+math.floor(sadd)+(r.random((B,n))<sadd%1);targetE=a[:,:,3]+eadd;targetEarly=targetE*newS;newEarly=np.floor(targetEarly)+(r.random((B,n))<targetEarly%1)
   assert np.all(newS>0) and np.all(newEarly>=0) and np.all(newEarly<=newS)
   assert np.all(newEarly<=a[:,:,4]) and np.all(newS-newEarly<=a[:,:,5])
   dE=a[:,:,1]-newEarly/newS;dS=newS-a[:,:,0];pe,_,_=sign_ps(dE);ps,_,_=sign_ps(dS);psE.append(pe);psS.append(ps);diffE.append(dE);diffS.append(dS);candidateS.append(newS);opchecks.append(True)
  he=matrix_holm(np.column_stack(psE));hs=matrix_holm(np.column_stack(psS));summ={}
  for j,arm in enumerate(ARMS):
   dE=diffE[j];dS=diffS[j];detE=(he[:,j]<.01)&(dE.mean(axis=1)>0);detS=(hs[:,j]<.01)&(dS.mean(axis=1)>0);det=detE&detS;k=int(det.sum());lower=float(beta.ppf(.05,k,B-k+1)) if k else 0.;v=np.sort(candidateS[j],axis=1);inside=(v[:,math.ceil(.025*n)-1]<=66)&(66<=v[:,math.ceil(.975*n)-1]);summ[arm]=dict(proxy=SOURCES[j][2],E8_detections=int(detE.sum()),E8_power=float(detE.mean()),S2_detections=int(detS.sum()),S2_power=float(detS.mean()),joint_detections=k,joint_power=k/B,lower95=lower,pass_power=lower>=.8,mean_E8_decrease=float(dE.mean()),mean_S2_increase=float(dS.mean()),S2_66_containment_frequency=float(inside.mean()),integer_counts_valid=True,early_late_opportunity_caps_valid=True)
  by_n[str(n)]=dict(n=n,arms=summ,all_pass=all(z['pass_power'] for z in summ.values()))
  # Save only compact per-replicate tests; ignored bulk, reproducible.
  np.savez_compressed(GEN/f'power_n{n}.npz',E8_Holm=he,S2_Holm=hs)
  clock(f'Stage2 power n{n} checkpoint all_pass={by_n[str(n)]["all_pass"]}')
  if by_n[str(n)]['all_pass']:chosen=n;break
 result=dict(status='PASS' if chosen else 'CAPABILITY FAIL',pass_capability=chosen is not None,pilot_n=chosen,replications=B,seed=SEED,actual_tied_floors=floors,TB3_self_comparison=stats.paired_shift([0.]*32),by_n=by_n,centering=centering,plan_sha256=pin(OUT/'CAPABILITY_PLAN.json')['sha256'],scope='Saved contrast proxy power conditional on frozen nine-book/source/key prior. Score-level integer count plants, not cipher realization or candidate pilot. Main/pilot forbidden after failure; no Eye access.')
 save('CAPABILITY.json',result);return result
if __name__=='__main__':run()
