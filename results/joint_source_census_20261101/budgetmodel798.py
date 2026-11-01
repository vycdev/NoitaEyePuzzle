"""Prospective allocation, immutable counts; no timing or census at import."""
from base798 import *
from types import MappingProxyType
COUNTS=MappingProxyType(dict(historical_proposals=5,historical_source_objects=15,historical_selected_suffixes=10,acceptance_fixture_proposals=8,acceptance_fixture_rows=24,acceptance_fixture_kinds=2,rendered_control_tables=24,faulty_consumers=79,geometry_boundary_rows=8,geometry_category_rows=8,residual_states=2,production_proposals=9652,production_laws=3,production_source_objects=28956,accepted_sources_per_law=2048,accepted_laws=2,accepted_sources=4096,attribution_shifts=2,independent_validation_sources=4096,balanced_main_validation_sources=24,rendered_production_tables=4,rendered_production_row_bound=600,proposal_join_passes=2,donor_aggregation_passes=2,production_node_processes=2,production_python_processes=9,validation_control_replays=1,long_fixture_sources=1,long_fixture_shifts=2,delivery_reserve_seconds=1800))
MODEL=dict(version=2,counts=dict(COUNTS),margin=1.25,repeats=['empty','warm'],fixture_selection='exact796 pilot identity union only; no extra historical proposal seed',allocation='max measured per-object variable costs, including supplied long/large-component fixture for attribution and independent validation; 25% margin on variable costs plus actual per-process cold/import overhead, fixed planning/join/renderer/control costs',startup='One cold book/import startup per actual process; two persistent production Node processes (main and accepted); separate persistent Python analysis, attribution and validation processes. No source-per-process architecture.',stages=dict(relocation_limit_seconds=2100,pilot_limit_seconds=1200,census_limit_seconds=4200,attribution_limit_seconds=3900,validation_delivery_limit_seconds=3000),large_fixture='two supplied degree-three donors sharing a 90-column periodic passage, surviving clipping; no new historical source draw',no_second_refit=True)

def predict(metrics):
 c=COUNTS
 node_variable=max(m['node_variable_seconds']/c['historical_source_objects'] for m in metrics)
 observation=max(m['observation_seconds']/c['historical_source_objects'] for m in metrics)
 suffix=max(m['warm_suffix_seconds']/c['historical_selected_suffixes'] for m in metrics)
 attribution=max(max(m['historical_attribution_seconds']/c['historical_selected_suffixes'],m['large_attribution_seconds']) for m in metrics)
 validation=max(max(m['historical_validation_seconds']/c['historical_selected_suffixes'],m['large_validation_seconds']) for m in metrics)
 balanced=max(m['measurement_validation_seconds']/c['historical_source_objects'] for m in metrics)
 serialization=max(m['serialization_seconds']/c['historical_source_objects'] for m in metrics)
 fixed=(c['production_node_processes']*max(m['node_fixed_seconds'] for m in metrics)
        +c['production_python_processes']*max(m['python_fixed_seconds'] for m in metrics)
        +3*max(m['python_book_setup_seconds'] for m in metrics)
        +max(m['planning_seconds'] for m in metrics)*2
        +max(m['control_replay_seconds'] for m in metrics))
 variable=dict(node=node_variable*(c['production_source_objects']+c['accepted_sources']),observation=observation*c['production_source_objects'],suffix=suffix*(c['production_proposals']*c['accepted_laws']+2*c['accepted_sources']),attribution=attribution*c['accepted_sources'],validation=validation*c['independent_validation_sources'],balanced=balanced*c['balanced_main_validation_sources'],serialization=serialization*(c['production_source_objects']+c['accepted_sources']))
 variable['proposal_join']=c['proposal_join_passes']*max(m['join_seconds'] for m in metrics)*(c['production_proposals']/c['historical_proposals'])
 variable['donor_aggregation']=c['donor_aggregation_passes']*max(m['donor_aggregation_seconds'] for m in metrics)*(c['accepted_sources']/c['historical_selected_suffixes'])
 variable['renderer_json']=2*c['rendered_production_row_bound']*max(m['renderer_seconds']/m['renderer_rows'] for m in metrics)
 variable['attribution_serialization']=c['accepted_sources']*max(m['large_serialization_seconds'] for m in metrics)
 return dict(variable_seconds=variable,variable_sum_seconds=sum(variable.values()),fixed_overhead_seconds=fixed,forecast_seconds=fixed+MODEL['margin']*sum(variable.values()),per_object_seconds=dict(node=node_variable,observation=observation,suffix=suffix,attribution=attribution,validation=validation,serialization=serialization),counts=dict(c))

def validate_counts(model):
 assert model==MODEL
 c=model['counts'];assert c['production_source_objects']==c['production_proposals']*c['production_laws']
 assert c['accepted_sources']==c['accepted_sources_per_law']*c['accepted_laws']
 assert c['historical_source_objects']==15 and c['acceptance_fixture_rows']==24
 assert c['production_node_processes']==2 and c['production_python_processes']==9
 return True

if __name__=='__main__':
 clock('stage1_allocation_model_before');assert not (D/'ALLOCATION_MODEL.json').exists()
 validate_counts(MODEL);save('ALLOCATION_MODEL.json',MODEL);save('ALLOCATION_PIN.json',dict(sha256=sha(D/'ALLOCATION_MODEL.json'),implementation=sha(D/'budgetmodel798.py'),clock=clock('stage1_allocation_model_frozen')))
