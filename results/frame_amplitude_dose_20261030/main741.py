from run741 import *
import numpy as np

def power_and_main(samples=1000):
 clock('stage4_power_before');sel=load(D/'SELECTION.json');chosen=sel['chosen'];assert chosen
 t=load(D/'PILOT_CHECKPOINT.json');c=t['component_ms'];nA=len(chosen);forecasts={};njobs=(nA+2)*256;npacks=t['packets'];nulls=(nA+1)*64
 for n in (2048,1024):
  nn=n//4;d=dict(source=c['source']/1000/256*n,original=c['original']/1000/njobs*n*(nA+1),null=c['null']/1000/nulls*nn*(nA+1),score_physical=t['scoring_plus_physical_seconds']/npacks*(n+nn)*(nA+1),independent_slow_validation=900,report=60,power=120)
  d['total_doubled']=2*sum(d.values());forecasts[str(n)]=d
 left=clock('stage4_power_forecast');fit=[n for n in(2048,1024) if forecasts[str(n)]['total_doubled']<left];save('FORECAST.json',dict(component_forecasts=forecasts,remaining_research_seconds=left,delivery_reserved=RESERVE,all_components_doubled=True))
 if not fit:save('STAGE_STATUS.json',dict(verdict='TIME_FORECAST_STOP',main='Doubled forecast below1024 does not fit'));return
 n=max(fit);null_n=n//4;rng=np.random.default_rng(741090000);reports=[]
 def mk(cs,es,zs,id):
  out=[]
  for i,(c,e,z) in enumerate(zip(cs,es,zs)):
   R,J,M=(370,115,255) if e else (350,120,230) if z<.35 else (380,100,280) if z<.70 else (350,105,245)
   r=dict(id=id,trial=i,language='en' if i%2==0 else 'fi',R=R,J=J,M=M,S2=80,occupancy_1_4=.02,occupancy_5_8=.08,Omega=.35+.2*float(z),hits={f:(bool(c) if f=='passages' else True) for f in T.FLOORS});r['joint']=joint_reduce(r);r['group_corner']=corner_reduce(r);r['E']=E_reduce(r);assert r['group_corner']==bool(c) and r['E']==bool(e);out.append(r)
  return out
 for coupling in ('independent','nested_positive','disjoint_negative'):
  counts=collections.Counter();flags=collections.Counter()
  for rep in range(samples):
   u=rng.random(n)
   if coupling=='independent':ac=u<.08;kc=rng.random(n)<.03;nc=rng.random(null_n)<.01;ae=ac&(rng.random(n)<.0025/.08);ke=kc&(rng.random(n)<.0015/.03)
   elif coupling=='nested_positive':ac=u<.08;kc=u<.03;nc=u[:null_n]<.01;ae=u<.0025;ke=u<.0015
   else:ac=u<.08;kc=u>.97;nc=u[:null_n]>.99;ae=u<.0025;ke=u>.9985
   vv=finalizer(mk(ac,ae,rng.random(n),chosen[0])+mk(kc,ke,rng.random(n),'K0')+mk(nc,np.zeros(null_n,bool),rng.random(null_n),chosen[0]+'_NULL'),[chosen[0]]);v=vv['all']['arms'][chosen[0]];counts[v['verdict']]+=1
   for f,x in v['flags'].items():flags[f]+=bool(x)
   if rep%200==199:clock('power_'+coupling+'_'+str(rep+1))
  k=counts['CANDIDATE'];reports.append(dict(coupling=coupling,samples=samples,successes=k,power=k/samples,exact95=cp(k,samples),verdict_counts=dict(counts),flag_counts=dict(flags)))
 powered=min(z['exact95'][0] for z in reports)>=.8;status=None if powered else 'UNPOWERED_COHORT';save('POWER.json',dict(status='POWERED' if powered else status,n=n,null_n=null_n,seed=741090000,reports=reports,actual_consumer='analysis739.finalizer, serialized complete planning rows, all three scopes; pooled CANDIDATE probability',boundary_receipt='FINALIZER_CONTROLS.json',planning=dict(arm_corner=.08,arm_E=.0025,K0_corner=.03,K0_E=.0015,null_corner=.01,S2=80,rise=[.02,.08],Omega='uniform[.35,.55] coupled to coordinate shape U',coordinates_nonE=[[350,120,230],[380,100,280],[350,105,245]],coordinates_E=[370,115,255]),couplings='Independent,nested positive,disjoint negative; E nested in own corner; per-arm law shared for each chosen arm, never an all-arms conjunction; R=J+M. Conditional planning distribution, not measured source power.'))
 save('ALLOCATION.json',dict(n=n,null_n=null_n,chosen=chosen,status=status or 'POWERED',seed=741400000,forecast=forecasts[str(n)]));seal('MAIN_FREEZE.json');clock('stage4_power_checkpoint')
 clock('stage6_main_before');rs=generate('main',741400000,['K0',*chosen],n,null_n);write_tables(rs,chosen,status=status,kills=sel['kills'],instrument=sel['instrument_gate']);save('VERDICT.json',finalizer(rs,chosen,status,sel['kills'],sel['instrument_gate']));tables('main',rs,chosen,status=status,kills=sel['kills'],instrument=sel['instrument_gate']);save('STAGE_STATUS.json',dict(verdict=load(D/'VERDICT.json')['all']['verdict'],main='COMPLETE',power='POWERED' if powered else status));clock('stage6_main_checkpoint')
if __name__=='__main__':power_and_main()
