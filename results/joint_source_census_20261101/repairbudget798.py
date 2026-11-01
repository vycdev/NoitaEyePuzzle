print('798_BUDGET_REPAIR_ENTRY',flush=True)
from base798 import *
clock('stage1_budget_repair_before')
retired=G/'retired_budget_v1';retired.mkdir(exist_ok=False)
names=['ALLOCATION_MODEL.json','ALLOCATION_PIN.json','TIMING_EMPTY.json','TIMING_WARM.json','REPEAT_PREDICTION.json','budgetmodel798.py','timing798.py']
for n in names:
 p=D/n
 if p.exists():(retired/n).write_bytes(p.read_bytes())
for n in ['timing_empty','timing_warm','timing_empty_0.log','timing_empty_0.watch.json','timing_warm_0.log','timing_warm_0.watch.json','pilot_node_empty_0.log','pilot_node_empty_0.watch.json','pilot_node_warm_0.log','pilot_node_warm_0.watch.json','pilot_empty_sources.jsonl','pilot_empty_sources.jsonl.timing.json','pilot_warm_sources.jsonl','pilot_warm_sources.jsonl.timing.json']:
 p=G/n
 if p.exists():p.rename(retired/n)
for n in ['ALLOCATION_MODEL.json','ALLOCATION_PIN.json','TIMING_EMPTY.json','TIMING_WARM.json','REPEAT_PREDICTION.json']:
 p=D/n
 if p.exists():p.unlink()
p=D/'budgetmodel798.py';t=p.read_text().replace('version=1','version=2')
a="""        +c['proposal_join_passes']*max(m['join_seconds'] for m in metrics)*(c['production_proposals']/c['historical_proposals'])
        +c['donor_aggregation_passes']*max(m['donor_aggregation_seconds'] for m in metrics)*(c['accepted_sources']/c['historical_selected_suffixes'])
        +2*c['rendered_production_row_bound']*max(m['renderer_seconds']/m['renderer_rows'] for m in metrics)
"""
assert a in t;t=t.replace(a,'')
a=" return dict(variable_seconds=variable,"
assert a in t;t=t.replace(a,""" variable['proposal_join']=c['proposal_join_passes']*max(m['join_seconds'] for m in metrics)*(c['production_proposals']/c['historical_proposals'])
 variable['donor_aggregation']=c['donor_aggregation_passes']*max(m['donor_aggregation_seconds'] for m in metrics)*(c['accepted_sources']/c['historical_selected_suffixes'])
 variable['renderer_json']=2*c['rendered_production_row_bound']*max(m['renderer_seconds']/m['renderer_rows'] for m in metrics)
 variable['attribution_serialization']=c['accepted_sources']*max(m['large_serialization_seconds'] for m in metrics)
 return dict(variable_seconds=variable,""")
p.write_text(t)
p=D/'timing798.py';t=p.read_text();a=" save('large_fixture.json',dict(q=q,attribution=large),folder)";assert a in t;t=t.replace(a," stamp=time.monotonic();save('large_fixture.json',dict(q=q,attribution=large),folder);large_serialization=time.monotonic()-stamp")
a=" result['phase_seconds']=";assert a in t;t=t.replace(a," result['large_serialization_seconds']=large_serialization\n result['phase_seconds']=")
p.write_text(t)
save('REPAIRS.json',dict(technical_repair=dict(reason='First timing rehearsal stopped at missing ind_aggregate import before a budget result',source_rng_counts_formula_unchanged=True,failed_child_collected=True),one_value_changing_pilot_correction=dict(reason='Arithmetic audit found join, donor aggregation and renderer costs classified as fixed rather than variable; move them under the required25% margin and explicitly charge large-attribution JSON serialization.',old_model='generated/retired_budget_v1/ALLOCATION_MODEL.json',source_rng_thresholds_fixtures_counts_unchanged=True,retired_before_final_freeze=True,fresh_full_fixture_replay_required=True,second_scientific_fault_stops=True),clock=clock('stage1_budget_repair_after')))
