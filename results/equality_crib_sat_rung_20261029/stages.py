"""Bounded pilot, freeze, sealed main, and post-seal finalization."""
from experiment import *

def pilot():
 assert json.loads((H/'REHEARSAL.json').read_text())['complete'];assert json.loads((H/'CORRESPONDENCE.json').read_text())['complete'];clock('stage2 pilot before');deadline=time.monotonic()+2400;trials=[];selected=None
 # Predeclared menu; 30-second complete-enumeration screens leave room to cover it.
 for index,(n,A,l) in enumerate((n,A,l) for n,A in [(12,4),(10,3),(8,3)] for l in [48,36,24]):
  seeds=range(322010000+index*10,322010004+index*10);label=f'pilot{index}';clock(f'stage2 candidate {index} before')
  seal=run(label,seeds,n,A,l,seconds=30,levels=('C1',),stop_at=deadline);rows=grade(json.loads((H/(label.upper()+'_SEAL.json')).read_text()));dump(G/(label+'_grade.json'),rows)
  wins={mode:sum(r['count_exact'] and r['classes_found']>0 and r['whole_s']<=300 for r in rows if r['mode']==mode and r['kind']=='plant') for mode in MODES}
  trial={'index':index,'n':n,'A':A,'l':l,'total_length':3*l,'complete_in_300':wins,'case_cap_s':30,'plant_profiles':[{x:r[x] for x in ('mode','pair','status','classes_found','count_exact','whole_s','build_s','variables','clauses','stats') if x in r} for r in rows if r['kind']=='plant'],'null_profiles':[{x:r[x] for x in ('mode','pair','status','classes_found','count_exact','whole_s') if x in r} for r in rows if r['kind']=='null']};trials.append(trial);dump(H/'PILOT.json',{'trials':trials,'selected':None,'complete':False});clock(f'stage2 candidate {index} checkpoint')
  if all(wins[m]>=3 for m in MODES):selected={'n':n,'A':A,'l':l,'index':index};break
  # Pilot nulls can be expensive. No capability claim is made from an early cap.
  if time.monotonic()>deadline-120:break
 # The owner requires a precise failure if the smallest size always caps.
 smallest=[t for t in trials if t['n']==8];always=bool(smallest) and all(all(not r['count_exact'] for r in t['plant_profiles']) for t in smallest)
 result={'trials':trials,'selected':selected,'complete':True,'status':'PASS' if selected else 'CAPABILITY_FAIL' if always else 'PILOT_TIME_LIMIT' if time.monotonic()>deadline-120 else 'NO_QUALIFYING_CANDIDATE','screen_rule':'30s complete enumeration; qualifies within300s; larger uncompleted cells remain UNKNOWN at300s, not proven failures','capability_fail_smallest':always};dump(H/'PILOT.json',result);clock('stage2 pilot checkpoint');return result

def freeze_main():
 pilot=json.loads((H/'PILOT.json').read_text());assert pilot['selected'];clock('stage3 before freeze');import pysat
 settings=pilot['selected'];code={name:digest(H/name) for name in ['experiment.py','cnf.py','physical.py','encoding308.py','controls.py','stages.py','PROTOCOL_DEVELOPMENT.md']};protocol={'freeze_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'start_utc':START.isoformat(),'code':code,'pysat_version':pysat.__version__,'solver':'CaDiCaL195 one worker','seeds':list(range(322000000,322000012)),'settings':settings,'case_cap_s':60,'class_cap':32,'cohort_outputs':144,'budget_forecast_s':144*60+900,'remaining_s':clock('stage3 forecast')['remaining_s'],'success_rule':'CAPPED if >4 C1 plant caps; else C1 >=9/12 complete sets min named accuracy>=.98 and >=9/12 nulls UNSAT =>CRIBS_IDENTIFY; else same C2=>CRIBS_PARTIAL; else CRIBS_INSUFFICIENT. Count/time caps both count. All cohort outputs seal before grading.','exhaustion':'UNSAT is solver-exhaustive without independent proof certificate.','blinding':'Procedural separation: solver receives ciphertext and declared cribs only; no key or full text. Generator/evaluator trusted; no claim answers are inaccessible to the root executor.'}
 assert protocol['remaining_s']>protocol['budget_forecast_s'];dump(H/'FREEZE.json',protocol);clock('stage3 freeze checkpoint')
 return protocol

def mainrun():
 protocol=freeze_main();s=protocol['settings'];seal=run('main',protocol['seeds'],s['n'],s['A'],s['l'],seconds=protocol['case_cap_s']);clock('stage3 all outputs closed before grading');dump(H/'MAIN_CLOSED.json',{'seal':digest(H/'MAIN_SEAL.json'),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'outputs':len(seal['rows'])})
 for name,pin in protocol['code'].items():assert digest(H/name)==pin
 rows=grade(json.loads((H/'MAIN_SEAL.json').read_text()));summary=write_report(rows,H/'MAIN_TABLE.md');dump(H/'ASSESSMENT.json',summary);dump(G/'main_grade.json',rows);dump(H/'VALIDATION.json',{'code_hashes_match':True,'all_seed_replays':len(rows),'all_witness_replays':sum(r['classes_found'] for r in rows),'physical_ticks':summary['physical_ticks'],'no_mismatch':True,'all_outputs_closed_before_grading':True,'graded':digest(G/'main_grade.json')});clock('stage3 graded checkpoint')

def finish_manifest():
 dump(H/'GENERATED_MANIFEST.json',{'regenerate':'See REPRODUCE.md; generated data and bulk are ignored.','files':[{'path':str(p.relative_to(H)),**digest(p)} for p in sorted(G.rglob('*')) if p.is_file()]});clock('manifest checkpoint')

if __name__=='__main__':
 try:
  if sys.argv[1]=='pilot':pilot()
  elif sys.argv[1]=='main':mainrun()
  elif sys.argv[1]=='manifest':finish_manifest()
  else:raise ValueError(sys.argv[1])
 except BaseException as e:
  dump(H/'STAGE_ERROR.json',{'stage':sys.argv[1],'error':repr(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});raise
