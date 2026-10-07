import json
from pathlib import Path
s=json.loads(Path('results/lzw_reset_design_v2/DESIGN_RESULT.json').read_text(encoding='utf-8'))['body_direction_pair_reset_analysis']
for d in ('forward','reverse'):
  a=s[d+'_periodic']['period_summaries']
  common=[{'p':x['period'],'phases':x['common_phase_options']} for x in a if x['common_phase_options']]
  body=[{'p':x['period'],'resets':x['body_specific_phase_option']['total_internal_resets']} for x in a if x['body_specific_phase_option'] is not None]
  print(json.dumps({'direction':d,'common':common,'body_specific_periods':body},sort_keys=True))
