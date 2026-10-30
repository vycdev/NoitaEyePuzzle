from analysis741 import *
from second741 import verify

def generate(stage,base,arms,n,null_n=0):
 clock(stage+'_before');g=G/stage;g.mkdir(exist_ok=False);jobs=[]
 for i,t in enumerate(balanced(base,n)):
  for a in arms:jobs.append(dict(id=a,trial=t,stage=stage,null=i<null_n and a not in ('R_6_1','R_6_3','K0_INDEPENDENT')))
 save('jobs.json',jobs,g);t0=time.monotonic();node('worker741.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE-600,timeout=clock(stage+'_worker'));generation=time.monotonic()-t0;t0=time.monotonic();rs=[];chars=0;nulls=0;parents={};last=None
 with (g/'rows.jsonl').open('w') as f:
  for p in rows(g/'packets.jsonl'):
   if p['trial']!=last:parents={};last=p['trial']
   if p['control']:S.null_verify(p,parents[p['parent_id']]);nulls+=1
   else:parents[p['id']]=p;chars+=verify(p)
   r=score(p);rs.append(r);f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n');assert r['closure_status']!='UNKNOWN','detector closure cap'
   if len(rs)%128==0:clock(stage+'_score_'+str(len(rs)))
 scoring=time.monotonic()-t0;save(stage.upper()+'_CHECKPOINT.json',dict(status='COMPLETE',n=n,arms=arms,null_n=null_n,packets=len(rs),generation_seconds=generation,scoring_plus_physical_seconds=scoring,component_ms=load(g/'packets.jsonl.TIMING.json'),independent_physical_characters=chars,all_originals_physically_reencrypted_and_decoded=True,all_nulls_checked=nulls,files=[pin(g/x) for x in ('jobs.json','packets.jsonl','rows.jsonl')]))
 clock(stage+'_checkpoint');return rs

def tables(stage,rs,arms,status=None,kills=None,instrument=False):
 prefix=stage.upper()+'_';bundle(rs,arms,prefix=prefix,status=status,kills=kills,instrument=instrument,filter_only=stage=='screen' and status is None);z=details(rs);save(prefix+'DETAILS.json',z);(D/(prefix+'DETAILS.md')).write_text(render_details(z));(D/(prefix+'COMPACT.md')).write_text(compact_table(rs,[a for a in ORDER if any(r['id']==a for r in rs)]));return z

def map_control():
 clock('stage3_MAP_rule_control_before');checkseal('PRE_BLOCK_SEAL.json');assert load(D/'CONTROL_CHECKLIST.json')['status']=='DONE_BEFORE_FIRST_NATURAL_BLOCK'
 rs=generate('map_control',741100000,['K0','R_6_3','K0_INDEPENDENT'],64);by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');delta={a:statistics.median(by[a,t]['J']-by['K0',t]['J'] for t in ts) for a in ('R_6_3','K0_INDEPENDENT')};ok=delta['R_6_3']<-10 and delta['K0_INDEPENDENT']>=-10;save('MAP_CONTROL.json',dict(status='PASS' if ok else 'FAILED_CONTROL',paired_median_J_differences=delta,n=64));tables('map_control',rs,[],status='NO_ELIGIBLE_ARM')
 if not ok:save('VERDICT.json',finalizer(rs,ARMS,'FAILED_CONTROL'));save('STAGE_STATUS.json',dict(verdict='FAILED_CONTROL',reason='reference MAP rule control failed'))
 clock('stage3_MAP_rule_control_checkpoint');return ok

def mass_arms():
 clock('stage4_mass_arms_before');node('mass741.cjs',json.dumps(ARMS),741030000,D/'MASS_ARMS.json',timeout=600);mass=load(D/'MASS_ARMS.json');save('MASS_SUMMARY.json',[dict(id=x['id'],below=x['below'],n=64,exact95=cp(x['below'],64),MASS_GAP_KILL=x['MASS_GAP_KILL']) for x in load(D/'MASS_CONTROLS.json')+mass]);from mass_validate741 import audit as mass_audit
 mass_audit('arms');clock('stage4_mass_arms_checkpoint')

def select_screen(rs,mass,pred):
 km=statistics.median(r['J'] for r in rs if r['id']=='K0');result=[]
 for a in ARMS:
  v=[r for r in rs if r['id']==a];med=lambda k:statistics.median(r[k] for r in v if r[k] is not None) if any(r[k] is not None for r in v) else None;flags=dict(no_double=not any(r['doubles'] for r in v),mass_OK=not mass[a]['MASS_GAP_KILL'],Omega=med('Omega') is not None and med('Omega')>=.2,S2_band=45<=med('S2')<=95,J_near_K0=abs(med('J')-km)<=15)
  result.append(dict(arm=a,flags=flags,passer=all(flags.values()),medianS2=med('S2'),medianE8=med('E8'),pooledE8=(sum(sum(r['lag_counts'][:8]) for r in v)/sum(r['S2'] for r in v) if sum(r['S2'] for r in v) else None),medianJ=med('J'),medianOmega=med('Omega'),corners=sum(r['group_corner'] for r in v),E=sum(r['E'] for r in v),n=len(v),mass_below=mass[a]['below'],mass_kill=mass[a]['MASS_GAP_KILL'],occupancy1_4=sum(sum(r['lag_counts'][:4]) for r in v)/sum(sum(r['opportunities'][:4]) for r in v),occupancy5_8=sum(sum(r['lag_counts'][4:8]) for r in v)/sum(sum(r['opportunities'][4:8]) for r in v),predictedS2=pred[a]['medianS2'],predictedE8=pred[a]['medianE8']))
 chosen=[r['arm'] for r in sorted([x for x in result if x['passer']],key=lambda r:(r['pooledE8'],r['medianJ'],ARMS.index(r['arm'])))[:2]];label=curve(result)
 return result,chosen,label,km

def screen():
 clock('stage4_dose_screen_before');mass={x['id']:x for x in load(D/'MASS_ARMS.json')};rs=generate('screen',741200000,['K0',*ARMS],128);result,chosen,label,km=select_screen(rs,mass,load(D/'PREDICTIONS.json'));save('SCREEN.json',dict(status='SELECTED' if chosen else 'NO_ELIGIBLE_ARM',rows=result,chosen=chosen,K0_medianJ=km,curve_label=label,filter_only=True,placement_inference=False));tables('screen',rs,ARMS,status='NO_ELIGIBLE_ARM' if not chosen else None)
 if not chosen:save('VERDICT.json',finalizer(rs,ARMS,'NO_ELIGIBLE_ARM'));save('STAGE_STATUS.json',dict(verdict='NO_ELIGIBLE_ARM',pilot='NOT_APPLICABLE',power='NOT_APPLICABLE',main='NOT_APPLICABLE'))
 clock('stage4_dose_screen_checkpoint');return chosen

def pilot(chosen):
 clock('stage5_pilot_before');rs=generate('pilot',741300000,['K0',*chosen,'R_6_1'],256,64);by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');K=[by['K0',t] for t in ts];kills={a:kill_arm([by[a,t] for t in ts],K) for a in chosen};selected=[a for a in chosen if not kills[a]['kill']];instrument=sum(r['group_corner'] for r in rs if r['id']=='R_6_1')>sum(r['group_corner'] for r in K);save('SELECTION.json',dict(status='SELECTED' if selected else 'KILLED',chosen=selected,pilot_arms=chosen,kills=kills,instrument_gate=instrument,instrument_counts={a:sum(r['group_corner'] for r in rs if r['id']==a) for a in ('K0','R_6_1')}));tables('pilot',rs,chosen,status='KILLED' if not selected else None,kills=kills,instrument=instrument)
 if not selected:save('VERDICT.json',finalizer(rs,chosen,'KILLED',kills,instrument));save('STAGE_STATUS.json',dict(verdict='KILLED',power='NOT_NEEDED_FULLY_KILLED_MENU',main='NOT_APPLICABLE'))
 clock('stage5_pilot_checkpoint');return selected

if __name__=='__main__':
 if sys.argv[1]=='map':map_control()
 elif sys.argv[1]=='mass':mass_arms()
 elif sys.argv[1]=='screen':screen()
 elif sys.argv[1]=='pilot':pilot(load(D/'SCREEN.json')['chosen'])
