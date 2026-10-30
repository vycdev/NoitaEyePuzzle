"""Delivery-only control-coverage audit and binding override. No new sampling."""
from analysis710 import *
import shutil
clock('delivery_control_coverage_audit',delivery=True)
original=load(D/'VERDICT.json');assert original['all']['verdict']=='NONE'
# The list is the executed pre-group instrumentation, not a speculative runtime bug.
controls=load(D/'CONTROLS.json');assert 'other_actual_mutants' in controls
observed=controls['other_actual_mutants'];assert observed==['lag0offbyone','detector minimum25','singleton counting','rankRnotR-J','strict floor>','MAP<=-10','exclusiveS2band','FLOOR<=half']
receipt=dict(status='FAILED_CONTROL',logic_fault_number=2,prior_fault='Period-one support instrumentation omission; already repaired once before natural groups.',fault='Pre-group actual-faulty-consumer coverage omitted the E conjunction reducer and the combined corner reducer. Their parts/thresholds and finalizer fixtures were checked, but that does not satisfy the explicit each-reducer requirement.',required='Stage3: controls all finished before any group; actual faulty consumer (real wrong code, not edited inputs) for each kill and reducer. Repair budget one logic fix; second logic fault FAILED_CONTROL stop.',evidence=dict(pre_group_controls=pin(D/'CONTROLS.json'),pre_group_control_script=pin(D/'controls710.py'),pre_group_seal=pin(D/'PRE_PILOT_SEAL.json'),executed_other_mutants=observed),ordering='Found in delivery after all cohorts and independent replay; no post-cohort mutant execution is represented as pre-group. Scientific functions are not claimed wrong; the control coverage/order is wrong.',action='No repair, extra cohort, tuning or gate/weight credit. Preserve descriptive outputs, deliver FAILED_CONTROL with empty score deltas.',research_work_after_discovery='none; only delivery/finalizer rebuilding on existing serialized rows')
save('CONTROL_COVERAGE_AUDIT.json',receipt);save('INITIAL_DESCRIPTIVE_VERDICT.json',original)
for name in ['VERDICT.md','PILOT_VERDICT.json','PILOT_VERDICT.md']:
 p=D/name;dst=G/'pre_control_override'/name;dst.parent.mkdir(exist_ok=True);shutil.copy2(p,dst)
sel=load(D/'SELECTION.json');a=load(D/'ALLOCATION.json');compared=[];temp=G/'failed_control_empty_rebuild';temp.mkdir(exist_ok=False)
for stage,prefix,kept in [('pilot','PILOT_',ARMS),('main','',a['chosen'])]:
 rr=list(rows(G/stage/'rows.jsonl'));v=finalizer(rr,kept,'FAILED_CONTROL',sel['kills'],sel['instrument_gate']);save(prefix+'VERDICT.json',v);(D/(prefix+'VERDICT.md')).write_text(markdown(v))
 dest=temp/stage;dest.mkdir();same=finalizer(list(reversed(json.loads(json.dumps(rr,sort_keys=True)))),kept,'FAILED_CONTROL',sel['kills'],sel['instrument_gate']);save(prefix+'VERDICT.json',same,dest);(dest/(prefix+'VERDICT.md')).write_text(markdown(same));assert same==v and (dest/(prefix+'VERDICT.md')).read_bytes()==(D/(prefix+'VERDICT.md')).read_bytes();compared+=[stage+'/'+prefix+'VERDICT.json',stage+'/'+prefix+'VERDICT.md']
save('CONTROL_OVERRIDE_REBUILD.json',dict(status='PASS',tables=compared,all_descriptive_numerical_values_preserved=True,score_deltas={},no_extra_research=True))
x=load(D/'VALIDATION.json');x['research_verdict']='FAILED_CONTROL';x['control_coverage_not_satisfied_before_groups']=True;save('VALIDATION.json',x)
clock('delivery_failed_control_checkpoint',delivery=True)
