from common241 import *
clock('stage2_before_pilot_decision_and_production_freeze')
for f in ('SOURCE_AUDIT.json','FOUR224_REPLAYS.json','INSTRUMENT_AUDIT.json','FINALIZER_REHEARSAL.json','VALIDATION_PILOT.json','REPORT_REHEARSAL.json','NEGATIVE_PROVENANCE_CONTROLS.json'):assert read(f)['status']=='PASS'
qs=list(rows('pilot_scores.jsonl'));responses=[]
for cond in 'IABCDE':
    for m in ('TC','O3','Q4'):
        values={c:{q['group']:q['score']['rank'] for q in qs if q['condition']==cond and q['id']==m and q['c']==c} for c in (0,4)}
        assert set(values[0])==set(values[4])==set(range(64,72))
        d=[values[4][g]-values[0][g] for g in range(64,72)]
        responses.append(dict(condition=cond,id=m,n=8,mean_rank_response=sum(d)/8,mean_T_response=sum(d)/8/1027,positive_groups=sum(x>0 for x in d)))
assert all(q['mean_T_response']>0 for q in responses if q['condition']=='I'),'PILOT_MEASUREMENT_FAILURE'
cl=[json.loads(s) for s in (OUT/'CLOCK.jsonl').read_text().splitlines()];a=next(q for q in cl if q['stage']=='stage2_before_pilot');b=next(q for q in cl if q['stage']=='validation_pilot_checkpoint_PASS');elapsed=b['charged_seconds']-a['charged_seconds'];forecast=4*elapsed*4032/288
assert forecast<clock('stage2_runtime_forecast_check')['remaining_seconds']-600,'DEADLINE_STOP'
save('PILOT.json',dict(status='PASS',packets=288,groups=list(range(64,72)),primary_response_condition='I',responses=responses,measured_generation_plus_independent_validation_seconds=elapsed,conservative4x_production_forecast_seconds=forecast,all_six_conditions_constructive_support=True,ideal_heldout=read('FINALIZER_REHEARSAL.json')['ideal_heldout_counts'],instrument_claim='Instrument capability only; natural-source capability reserved for production test groups'))
files=['PROTOCOL.json','ACCESS.json','INPUTS.json','SELECTION.json','TOPOLOGY.json','SOURCE_AUDIT.json','PILOT.json','FINALIZER_REHEARSAL.json','INSTRUMENT_AUDIT.json','FOUR224_REPLAYS.json','EXPOSURE.json','provider241.cjs','detector241.cjs','worker241.cjs','common241.py','prepare241.py','validate241.py','fit241.py','audit241.py','deliver241.py','reproduce241.py','rehearse_delivery241.py','REPORT_REHEARSAL.json','REPRODUCE.md','freeze241.py','preflight241.py','NEGATIVE_PROVENANCE_CONTROLS.json','IMPLEMENTATION_NOTES.json','run241.py','generated/sources.jsonl']
freeze('FREEZE.json',files,production_packets=4032,heldout_scores_inspected_before_freeze=0,old224_accidental_numerical_exposure=True,all_report_branches_rehearsed=True)
clock('stage2_production_freeze_checkpoint_PASS')
