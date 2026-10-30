from common739 import *
clock('replacement_ready_before')
for n in ('CONTROLS.json','FINALIZER_CONTROLS.json','FULL_ADAPTER_REHEARSAL.json','ACTUAL_KILL_CONTROLS.json','EXHAUSTIVE_BOUNDARIES.json','FULL_SCORE_REPAIR_CONTROLS.json','COMPLETE_ADAPTER_REHEARSAL.json','ADAPTER_FIXTURE_PRIMITIVES.json','MASS_PHYSICAL_VALIDATION.json'):assert load(D/n)['status']=='PASS',n
from controls739 import primitive
from preblock_extra739 import enrich
from analysis739 import finalizer,markdown
# Existing finalizer/reducer values stay exactly the same after adding adapter coverage.
for c in load(D/'FINALIZER_CONTROLS.json')['cases']:
 status=c['case'] if c['case'] in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','UNPOWERED_COHORT') else None
 assert markdown(finalizer(primitive(c['case'],c['arm']),[c['arm']],status,instrument=True))==c['rendered']
c=load(D/'CONTROL_CHECKLIST.json');c['status']='DONE_BEFORE_FIRST_REPLACEMENT_NATURAL_BLOCK';c['attempt']='replacement';c['complete_raw_score_receipt']='FULL_SCORE_REPAIR_CONTROLS.json';c['complete_validation_adapter_receipt']='COMPLETE_ADAPTER_REHEARSAL.json';c['initial_overstatement']='CONTROL_COVERAGE_REPAIR.json';save('REPAIRED_CONTROL_CHECKLIST.json',c)
# The strict replacement seal explicitly includes the amended input IDs/checklist.
seal('REPAIRED_PRE_BLOCK_SEAL.json');z=load(D/'REPAIRED_PRE_BLOCK_SEAL.json');z['files']+=[pin(D/n) for n in ('REPAIRED_PROTOCOL.json','REPAIRED_CONTROL_CHECKLIST.json','COMPLETE_ADAPTER_REHEARSAL.json','FULL_SCORE_REPAIR_CONTROLS.json')];save('REPAIRED_PRE_BLOCK_SEAL.json',z)
save('REPAIRED_ATTEMPT.json',dict(status='READY',source_draws_so_far=0,utc=dt.datetime.now(dt.timezone.utc).isoformat(),logic_repairs_used=1,remaining_logic_repairs=0,initial_attempt='FAILED_CONTROL, preserved; no initial cohort receives credit',model_or_threshold_changes=0,source_ID_change='Unconditional fresh namespace; same balanced source law',seal=pin(D/'REPAIRED_PRE_BLOCK_SEAL.json')));clock('replacement_ready_checkpoint')
