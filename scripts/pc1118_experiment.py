"""Calibration, frozen puzzle pilot, sealed outputs and post-seal grading."""
from pc1118_builder import *
from pc1118_controls import literal,literal_inverse
from concurrent.futures import ProcessPoolExecutor,as_completed
import pc1118_readability as cards

def calibrate():
 clock('stage2_before');cohort=read(R/'BUILDER1118_calibration.json');cases=cohort['cases'];assert len(cases)==8
 base=dict(min_length=24,max_trim=4,breaks=1,floor_absolute=1);anatomy=[]
 for c in cases:
  x=read(ROOT/c['answer']['path']);hits=independent_detect(x['ciphertext']);satisfied=[j for j,h in enumerate(hits)if core_holds(x['plaintext'],h,base)];full=[j for j,h in enumerate(hits)if copies_hold(x['plaintext'],[h])]
  anatomy.append(dict(case=c['case'],detected=len(hits),full_source_copies=len(full),core_satisfied=len(satisfied),satisfied_indices=satisfied,core_failures=[j for j in range(len(hits))if j not in satisfied]))
 grid=[]
 for f in [1,.95,.9,.85,.8,.75,.7,.65,.6,.55,.5,.45,.4,.35,.3,.25,.2,.15,.1]:
  r=dict(base,floor_fraction=f);kept=[a['case']for a in anatomy if a['core_satisfied']>=floor_count([None]*a['detected'],r)];grid.append(dict(floor_fraction=f,retained=len(kept),cases=kept,required=[floor_count([None]*a['detected'],r)for a in anatomy]))
 choice=max(grid,key=lambda g:(g['retained'],g['floor_fraction']));rule=dict(base,floor_fraction=choice['floor_fraction'])
 write(R/'CORERULE1118.json',dict(status='FROZEN_AFTER_CALIBRATION_ONLY',rule=rule,selection='Maximum training retention, then max fraction in predeclared descending0.05grid; trim4/min24/onebreak fixed before inspecting calibration truth. No pilot/gate answers or Eye data used.',grid=grid,calibration=anatomy,retained=choice['retained'],calibration_call_cap=6,pilot_call_cap=10,class_cap=256,members_per_case=21,workers=2,solver=pin(ROOT/'scripts/pc1118_model.py'),builder=pin(ROOT/'scripts/pc1118_builder.py'),soundness=pin(R/'SOUNDNESS1118.md')))
 clock('stage2_rule_frozen',fraction=rule['floor_fraction'],retained=choice['retained']);checkpoint('freeze optional core rule after eight training plants')

def one_call(task):
 ct=read(ROOT/task['input']['path'])['ciphertext'];hits=independent_detect(ct);assert hits==frozen_detect(ct);members={m['name']:m for m in read(R/'MEMBERS1118.json')};run_solve=solve
 if task.get('presolve_mode'):
  from pc1118_timing import configured_solve
  run_solve=configured_solve(task['presolve_mode'])
 out=run_solve(members[task['member']],ct,hits,task['rule'],cap=task['cap'],limit=256);p=G/f"outputs/{task['phase']}_{task['kind']}{task['case']}_{task['member']}.json";write(p,out)
 return dict(phase=task['phase'],case=task['case'],kind=task['kind'],member=task['member'],true_member=task['true_member'],**{k:v for k,v in out.items()if k!='witnesses'},output=pin(p),input=task['input'])

def tasks_for(phase,cases,cap):
 members=read(R/'MEMBERS1118.json');rule=read(R/'CORERULE1118.json')['rule'];tasks=[]
 for c in cases:
  names=[c['member']]+[m['name']for m in random.Random((1118110000 if phase=='calibration'else 1118210000)+c['case']).sample([m for m in members if m['name']!=c['member']],20)]
  for kind in ['plant','null']:
   if kind=='null'and 'null'not in c:continue
   for name in names:tasks.append(dict(phase=phase,case=c['case'],kind=kind,member=name,true_member=name==c['member'],input=c['input'if kind=='plant'else'null'],rule=rule,cap=cap,presolve_mode=read(R/'TIMING1118.json')['chosen']if phase=='pilot'else None))
 return tasks

def run_tasks(tasks,phase):
 rows=[]
 with ProcessPoolExecutor(max_workers=2)as pool:
  futures={pool.submit(one_call,t):t for t in tasks}
  for f in as_completed(futures):
   row=f.result();rows.append(row);write(G/f'{phase}_call_progress.json',rows);print('CALL',phase,len(rows),len(tasks),row['case'],row['kind'],row['member'],row['status'],row['key_count'],round(row['seconds'],3),flush=True)
 rows.sort(key=lambda r:(r['case'],r['kind'],not r['true_member'],r['member']));return rows

def calibration_calls():
 clock('stage2_calibration_calls_before');assert read(R/'CONTROLS1118.json')['status']=='PASS';cases=read(R/'BUILDER1118_calibration.json')['cases'];rule=read(R/'CORERULE1118.json')['rule'];supplied=[]
 for c in cases:
  x=read(ROOT/c['answer']['path']);hits=independent_detect(x['ciphertext']);out=solve(x['member'],x['ciphertext'],hits,rule,supplied=x['naming'],cap=20);holds=rule_holds(x['plaintext'],hits,rule);assert out['count_exact']and out['key_count']==int(holds)
  p=G/f"outputs/calibration_supplied{c['case']}.json";write(p,out);supplied.append(dict(case=c['case'],retained=holds,key_count=out['key_count'],count_exact=True,output=pin(p),not_recovery=True))
 rows=run_tasks(tasks_for('calibration',cases,6),'calibration');write(R/'CALIBRATION1118.json',dict(status='COMPLETE_FROZEN_BUDGET',rows=rows,calls=len(rows),status_counts=dict(collections.Counter(r['status']for r in rows)),key_count=sum(r['key_count']for r in rows),counts_are_exact=all(r['count_exact']for r in rows),truth_retention=read(R/'CORERULE1118.json')['calibration'],supplied_key_checks=supplied,certified_minimum_plant_keys=sum(x['key_count']for x in supplied)));clock('stage2_complete',calls=len(rows));checkpoint('stage2 controls and calibration key counts')

def pilot_seal():
 clock('stage3_before');assert read(R/'CONTROLS_PILOT1118.json')['status']=='PASS';pushed(R/'CORERULE1118.json');pushed(R/'TIMING1118.json');cases=build_cohort('pilot',4,1118200000,1118250000);assert len(cases)==4
 for p in read(R/'PINS1118.json')['files']:
  if p['path']!='AGENTS.md':assert sha(ROOT/p['path'])==p['sha256'],('DEPENDENCY_PIN_CHANGED',p['path'])
 tasks=tasks_for('pilot',cases,20);write(R/'PILOT_FREEZE1118.json',dict(status='SEALED_BEFORE_ANY_PILOT_CALL',cases=cases,tasks=tasks,core_rule=pin(R/'CORERULE1118.json'),model=pin(ROOT/'scripts/pc1118_model.py'),configuration=pin(ROOT/'scripts/pc1118_timing.py'),common=pin(ROOT/'scripts/pc1118_common.py'),caller=pin(ROOT/'scripts/pc1118_experiment.py'),training_configuration=pin(R/'TIMING1118.json'),budget_amendment='20seconds per fresh call, matching both training configuration probes; selected before any pilot generation. Core rule and equations unchanged from original10second planning placeholder.',builder=pin(ROOT/'scripts/pc1118_builder.py'),controls=pin(R/'CONTROLS_PILOT1118.json'),scorers=pin(R/'SCORERS1118.json'),cap_seconds=20,class_cap=256,workers=2,source_cohorts=pin(R/'RESERVATIONS1118.json'),selection='Only complete21member candidate unions; SELECTOR1076 log probability, then plaintext and naming lexical ties. A27v3 report only. No true-key hints or answer reads by call worker.',power='>=3/4 qualified plants: observed true naming found AND selected>=98%correct and literal legal same ciphertext for every residual; >=3/4 strict nulls complete with zero keys or all outputs A27v3 unreadable. Caps get no success or silent-null credit.',price='Primary341member census plus4Eye-parentnulls=1705calls; max observed complete end-to-end call time*1705/2<=4500seconds, plus detectors. Any incomplete call prevents a completion-price claim. Independent EMPTY verification, conflict minimization and leave-one-out forecast uses38primary-call equivalents per member/packet (primary+18deletion+18leave-one-out+1independent verification) and must also fit4500seconds.',owner_gate='Separate fresh4+4gate after Eye census; same frozen method; >=3/4>=98%pluscertifiedequivalence and exact full replay; nulls unreadable; qualifying framing required.',Eye_reads=0))
 clock('stage3_inputs_sealed',calls=len(tasks));checkpoint('seal four fresh pilot plants strict nulls and168calls before search')

def pilot_run():
 clock('stage3_calls_before');pushed(R/'PILOT_FREEZE1118.json');fr=read(R/'PILOT_FREEZE1118.json');assert fr['model']['sha256']==sha(ROOT/'scripts/pc1118_model.py')and fr['configuration']['sha256']==sha(ROOT/'scripts/pc1118_timing.py');rows=run_tasks(fr['tasks'],'pilot');write(R/'PILOT_OUTPUT_SEAL1118.json',dict(status='SEALED_BEFORE_ANSWER_GRADING',rows=rows,calls=len(rows),Eye_reads=0));clock('stage3_outputs_sealed');checkpoint('seal168pilot outputs before answer reveal');pilot_grade()

def pilot_grade():
 pushed(R/'PILOT_OUTPUT_SEAL1118.json');fr=read(R/'PILOT_FREEZE1118.json');rows=read(R/'PILOT_OUTPUT_SEAL1118.json')['rows'];cards.prepare();rule=read(R/'CORERULE1118.json')['rule'];members={m['name']:m for m in read(R/'MEMBERS1118.json')};plants=[];nulls=[];anatomy=[]
 for c in fr['cases']:
  ans=read(ROOT/c['answer']['path']);hits=independent_detect(ans['ciphertext']);sat=[j for j,h in enumerate(hits)if core_holds(ans['plaintext'],h,rule)];diag=solve(ans['member'],ans['ciphertext'],hits,rule,supplied=ans['naming'],cap=20);retained=rule_holds(ans['plaintext'],hits,rule);assert diag['count_exact']and diag['key_count']==int(retained);dp=G/f"outputs/pilot_supplied{c['case']}.json";write(dp,diag);anatomy.append(dict(case=c['case'],detected=len(hits),core_satisfied=len(sat),required=floor_count(hits,rule),true_key_retained=retained,satisfied_indices=sat,post_seal_supplied_key_diagnostic=dict(output=pin(dp),not_recovery=True,key_count=diag['key_count'])))
  for kind in ['plant','null']:
   calls=[r for r in rows if r['case']==c['case']and r['kind']==kind];complete=all(r['count_exact']for r in calls);union=[];truth_found=False
   ct=read(ROOT/c['input'if kind=='plant'else'null']['path'])['ciphertext']
   for r in calls:
    for w in read(ROOT/r['output']['path'])['witnesses']:
     m=members[r['member']];assert literal(m,w['text'],w['naming'])==ct and literal_inverse(m,ct,w['naming'])==w['text'];assert rule_holds(w['text'],independent_detect(ct),rule);union.append(dict(w,member=m['name']))
     if kind=='plant'and r['true_member']and all(w['naming'].index(y)==ans['naming'].index(y)for y in set(sum(ct,[]))):truth_found=True
   chosen=cards.select(union)if complete else None;best=chosen[1]if chosen else None;card=cards.features(best['text'])if best else None
   if kind=='plant':
    correct=sum(a==b for a,b in zip(sum(best['text'],[]),sum(ans['plaintext'],[])))if best else None;passed=bool(c['qualification']['qualified']and truth_found and best and correct>=math.ceil(.98*sum(L)))
    plants.append(dict(case=c['case'],qualified=c['qualification']['qualified'],true_member_key_count=sum(r['key_count']for r in calls if r['true_member']),key_count=sum(r['key_count']for r in calls),counts_exact=complete,truth_key_found=truth_found,true_key_retained=rule_holds(ans['plaintext'],hits,rule),selected=bool(best),correct=correct,fraction=correct/sum(L)if correct is not None else None,equivalence_certified=bool(best),exact_reencryption=bool(best),readability=card,success=passed))
   else:
    allcards=[cards.features(w['text'])for w in union];readable=sum(x['accepted_v3']for x in allcards);nulls.append(dict(case=c['case'],key_count=sum(r['key_count']for r in calls),counts_exact=complete,unresolved_calls=sum(not r['count_exact']for r in calls),readable_outputs=readable,success=complete and readable==0))
 complete=all(r['count_exact']for r in rows);mean=sum(r['seconds']for r in rows)/len(rows);mx=max(r['seconds']for r in rows);forecast=1705*mx/2;powered=sum(p['success']for p in plants)>=3 and sum(n['success']for n in nulls)>=3;full_forecast=38*forecast;priced=complete and full_forecast<=4500;status='POWERED_AND_PRICED'if powered and priced else'POWERED_NOT_PRICED'if powered else'PASSCORE_WALL'
 result=dict(status=status,POWERED=powered,PRICED=priced,calls=len(rows),status_counts=dict(collections.Counter(r['status']for r in rows)),plants=plants,nulls=nulls,anatomy=anatomy,mean_seconds=mean,max_seconds=mx,forecast_seconds_2workers_1705calls=forecast,forecast_mean_seconds_2workers_1705calls=1705*mean/2,completion_price_valid=complete,full_certificate_forecast_seconds=full_forecast,full_certificate_forecast_assumption='38primary-call equivalents per member/packet: primary,18deletion minimization,18leave-one-out,1independent verification; conservatively all deaths,18cores per packet. Additional null hits could add cost.',price_limit_seconds=4500,rule=rule,Eye_reads=0,readable_solver_outputs=sum(n['readable_outputs']for n in nulls)+sum(bool(p['readability']and p['readability']['accepted_v3'])for p in plants))
 write(R/'PILOT1118.json',result)
 if powered and not priced:write(R/'REQUEST_DRAFT_1118_READY.json',dict(forecast=full_forecast,cap_hours=min(48,math.ceil(full_forecast/3600)),frozen_settings=pin(R/'PILOT_FREEZE1118.json'),qualification='Draft only; no queue outputs read or queue modified.'))
 clock('stage3_complete',verdict=status);checkpoint('stage3 '+status+' power price and post-seal anatomy')

if __name__=='__main__':
 dict(calibrate=calibrate,calibration=calibration_calls,seal=pilot_seal,run=pilot_run,grade=pilot_grade)[sys.argv[-1]]()
