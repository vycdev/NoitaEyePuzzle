import json
from pathlib import Path
s=json.loads(Path('results/lzw_reset_design_v2/DESIGN_RESULT.json').read_text(encoding='utf-8'))['body_direction_pair_reset_analysis']
for d in ('forward','reverse'):
  p=s[d+'_periodic']['period_summaries']
  common=[(x['period'],z['phase'],z['total_internal_resets']) for x in p for z in x['common_phase_options']]
  body=[(x['period'],x['body_specific_phase_option']['total_internal_resets']) for x in p if x['body_specific_phase_option']]
  print(json.dumps({'direction':d,'common_min_period':min(x[0] for x in common),'common_min_resets':min((x[2],x[0],x[1]) for x in common),'body_phase_min_period':min(x[0] for x in body),'body_phase_min_resets':min((x[1],x[0]) for x in body),'periods_with_any_common_phase':[x['period'] for x in p if x['common_phase_options']]},sort_keys=True))
