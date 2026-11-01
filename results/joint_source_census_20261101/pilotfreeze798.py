print('798_PILOT_FREEZE_ENTRY',flush=True)
from base798 import *
from budgetmodel798 import COUNTS,MODEL,predict,validate_counts

def metrics(tag):
 m=read(D/('TIMING_'+tag.upper()+'.json'));w=read(G/('timing_'+tag+'_0.watch.json'))
 m['python_fixed_seconds']=max(.0,w['wall_seconds']-m['phase_seconds'])
 assert m['input_source_objects']==m['output_source_objects']==COUNTS['historical_source_objects']
 assert m['selected_suffixes']==COUNTS['historical_selected_suffixes']
 return m

def run():
 clock('stage1_freeze_'+sys.argv[1]+'_before');validate_counts(read(D/'ALLOCATION_MODEL.json'))
 assert sha(D/'ALLOCATION_MODEL.json')==read(D/'ALLOCATION_PIN.json')['sha256']
 assert sha(D/'budgetmodel798.py')==read(D/'ALLOCATION_PIN.json')['implementation']
 if sys.argv[1]=='predict_repeat':
  m=metrics('empty');assert not (D/'REPEAT_PREDICTION.json').exists()
  actual=read(G/'timing_empty_0.watch.json')['wall_seconds']+read(G/'pilot_node_empty_0.watch.json')['wall_seconds']
  # Actual startup is once for each of the two new processes. Two seconds of
  # explicit orchestration allowance covers filesystem and scheduler jitter.
  save('REPEAT_PREDICTION.json',dict(first_total_seconds=actual,second_upper_seconds=1.25*actual+2,fixed_orchestration_allowance_seconds=2,forecast=predict([m]),before_second_repeat=True,clock=clock('stage1_second_repeat_predicted')))
  return
 ms=[metrics(t) for t in ['empty','warm']]
 actual2=read(G/'timing_warm_0.watch.json')['wall_seconds']+read(G/'pilot_node_warm_0.watch.json')['wall_seconds']
 repetition=read(D/'REPEAT_PREDICTION.json');repeat_ok=actual2<=repetition['second_upper_seconds']
 forecast=predict(ms);faults=[]
 # Plant count/startup model mutations through the very same model validator.
 for field in ['historical_source_objects','acceptance_fixture_rows','production_proposals','production_laws','production_source_objects','accepted_sources_per_law','accepted_sources','independent_validation_sources','rendered_production_tables','production_node_processes','production_python_processes']:
  mutant=json.loads(canon(MODEL));mutant['counts'][field]+=1
  try:validate_counts(mutant)
  except AssertionError:faults.append(field)
  else:raise AssertionError('budget count mutation accepted: '+field)
 p=json.loads(canon(MODEL));p['startup']='charge cold setup per source'
 try:validate_counts(p)
 except AssertionError:faults.append('cold_per_source')
 else:raise AssertionError('startup mutation accepted')
 # A second, separate arithmetic check from named populations. This does not
 # call predict and rejects the historical reused24/15 variable defect.
 v=forecast['variable_seconds'];c=COUNTS
 assert forecast['counts']==dict(c) and c['production_source_objects']==28956 and c['accepted_sources']==4096
 assert v['node']==forecast['per_object_seconds']['node']*(28956+4096)
 assert v['attribution']==forecast['per_object_seconds']['attribution']*4096
 assert v['validation']==forecast['per_object_seconds']['validation']*4096
 assert abs(forecast['forecast_seconds']-(forecast['fixed_overhead_seconds']+1.25*sum(v.values())))<1e-8
 remaining=14400-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-1800
 weak=not repeat_ok
 passed=repeat_ok and forecast['forecast_seconds']<remaining
 result=dict(**{'pass':passed},late=False,weak=weak,slow=not weak and not passed,label='PASS' if passed else 'INSTRUMENT_WEAK' if weak else 'PILOT_TOO_SLOW',forecast=forecast,available_seconds=remaining,repeat_prediction=repetition['second_upper_seconds'],repeat_actual=actual2,repeat_prediction_pass=repeat_ok,metrics=ms,count_startup_mutations_rejected=faults,controls=read(D/'control_empty_validation.json')['status'],control_order='BEFORE_PRODUCTION',faulty_consumers_rejected=read(D/'CONTROL_REHEARSAL.json')['faulty_consumers_rejected'],clock=clock('stage1_pilot_after'))
 save('PILOT.json',result)
 if not passed:
  save('DECISION.json',dict(label=result['label'],reason='Prospective full allocation does not pass; no production authorized',production_proposals=0,production_sources=0,accepted_attributions=0,family_credit=0,key_bits=0,gate_credit=0));print(canon(result),flush=True);return
 files=['base798.py','prepare798.py','runner798.cjs','node798.py','production798.py','observer798.py','independent798.py','main798.py','controls798.py','controlvalidate798.py','validate798.py','sourcecheck798.py','books798.py','timing798.py','budgetmodel798.py','pilotfreeze798.py']
 save('FREEZE.json',dict(census_not_started=True,files={n:sha(D/n) for n in files},source_core=sha(G/'source_core798.cjs'),allocation_model=sha(D/'ALLOCATION_MODEL.json'),identities='original781 slot, ordinal, attempt, trial, law, source hash; no replacement draw',thresholds='unchanged793 s0/s3; M>=12,largest<=5,327<=R+20/22<=399,100<=J+5/7<=122',source_only=True,pilot_pass=True,forecast_seconds=forecast['forecast_seconds'],available_seconds=remaining,clock=clock('production_chain_frozen')))
 print(canon(result),flush=True)

if __name__=='__main__':run()
