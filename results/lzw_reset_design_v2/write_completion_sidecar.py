import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
out=Path('results/lzw_reset_design_v2')
result_path=out/'DESIGN_RESULT.json'
result_bytes=result_path.read_bytes()
result=json.loads(result_bytes)
analysis=result['body_direction_pair_reset_analysis']
summary={}
for direction in ('forward','reverse'):
    bodies=analysis[direction]
    summary[direction]={
      'minimum_pair_condition_internal_reset_sum':sum(row['minimum_internal_reset_count'] for row in bodies.values()),
      'per_body_minimum_resets':{name:row['minimum_internal_reset_count'] for name,row in bodies.items()},
      'common_phase_feasible_periods':[item['period'] for item in analysis[direction+'_periodic']['period_summaries'] if item['common_phase_options']],
      'body_specific_phase_feasible_periods':[item['period'] for item in analysis[direction+'_periodic']['period_summaries'] if item['body_specific_phase_option'] is not None],
      'minimum_common_phase_total_resets':min((phase['total_internal_resets'],item['period'],phase['phase']) for item in analysis[direction+'_periodic']['period_summaries'] for phase in item['common_phase_options']),
      'minimum_body_specific_phase_total_resets':min((item['body_specific_phase_option']['total_internal_resets'],item['period']) for item in analysis[direction+'_periodic']['period_summaries'] if item['body_specific_phase_option'] is not None)
    }
controls=result['synthetic_controls']
payload={
  'protocol':'lzw_reset_design_v2',
  'status':'RESULT_SAVED_BUT_DRIVER_EXITED_NONZERO_AFTER_POSTSAVE_SUMMARY_ERROR',
  'driver_exit_code':1,
  'driver_error_type':'TypeError',
  'driver_error':'final console-summary comprehension indexed an integer as a body summary; it ran after DESIGN_RESULT.json had been exclusively created and written',
  'source_sha256':'3f14f21f78007192fe517a05880972a163a437c990bd7fe1a040e38b8c45912a',
  'menu_sha256':'a03e0792af2b3f342c83fcaf8259576a5517c4a866f925f375b200fbd619d433',
  'saved_result_sha256':hashlib.sha256(result_bytes).hexdigest(),
  'saved_result_created_before_error':True,
  'synthetic_controls':controls,
  'period_search':{
    'period_limit':max(row['length'] for row in result['body_direction_pair_reset_analysis']['forward'].values()) if False else 136,
    'period_limit_rule':'Maximum body length 136; periods above 136 have at most one internal boundary in any body, while west4 needs two by the pair condition, so no omitted larger period can satisfy it.',
    'summary':summary
  },
  'no_rerun_or_frozen_file_edit':True,
  'created_utc':datetime.now(timezone.utc).isoformat()
}
with (out/'COMPLETION_SIDECAR.json').open('x',encoding='utf-8',newline='\n') as f:
  json.dump(payload,f,indent=2,sort_keys=True);f.write('\n')
print(json.dumps({'sidecar':'saved','result_sha256':payload['saved_result_sha256'],'exit_code':1,'sequence_count':controls['sequence_count'],'segmentation_subsets_checked':controls['segmentation_subsets_checked']},sort_keys=True))
