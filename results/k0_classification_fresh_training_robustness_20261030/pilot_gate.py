"""Conservative cost gate: budget both cohort and full regeneration, twice."""
from common import *
from saved_vector import read_json
clock('Stage3 before pilot budget/control decision')
a=read_json(CODE/'generated/pilot/COMPLETE.json');b=read_json(CODE/'generated/pilot_reconstruction/COMPLETE.json');r=read_json(CODE/'PILOT_RECONSTRUCTION.json');z=read_json(CODE/'generated/pilot/RESULT.json')
cost=a['elapsed_seconds']+b['elapsed_seconds'];need=2*3*cost+1800;c=clock('Stage3 pilot budget measurement')
passed=z['controls']['pass'] and r['status']=='PASS' and need<=c['remaining_seconds']
save('PILOT_GATE.json',dict(status='PASS' if passed else 'PILOT_STOP',excluded=True,original_complete_cohort_seconds=a['elapsed_seconds'],full_regeneration_seconds=b['elapsed_seconds'],projected_three_complete_plus_regenerated_cohorts=3*cost,required_twice_projection_plus_delivery_seconds=need,remaining_seconds=c['remaining_seconds'],controls=z['controls'],reconstruction=r,conservative_formula='2*3*(complete original cohort + complete regeneration cost)+1800; stricter than max-pass estimate stated in CODE_FREEZE',no_smaller_outcome_selected_study=True,pilot_eye_output='excluded/descriptive'))
if passed:
 save('MAIN_SELECTORS_FROZEN.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),exactly_three=True,cohorts=[dict(cohort='c'+str(c),training_base=384100000+10000*c,test_base=384105000+10000*c,bootstrap_base=384200000+10000*c,training_groups=128,test_groups=64) for c in range(3)],no_retry=True,null_reference=pin(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029/MAIN_NULL.json')),pipeline=pin(CODE/'CODE_FREEZE.json'),pilot_excluded=True))
clock('Stage3 pilot gate checkpoint')
print('PILOT PASS' if passed else 'PILOT_STOP')
