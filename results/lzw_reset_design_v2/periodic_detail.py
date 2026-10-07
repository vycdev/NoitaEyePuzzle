import json
from pathlib import Path
s=json.loads(Path('results/lzw_reset_design_v2/DESIGN_RESULT.json').read_text(encoding='utf-8'))['body_direction_pair_reset_analysis']
for d in ('forward','reverse'):
 p=s[d+'_periodic']['period_summaries']
 common=[x['period'] for x in p if x['common_phase_options']]
 specific=[x['period'] for x in p if x['body_specific_phase_option']]
 for target in [46,35,68]:
  x=next((x for x in p if x['period']==target),None)
  if x:
   print(json.dumps({'d':d,'P':target,'common':x['common_phase_options'],'specific':x['body_specific_phase_option']},sort_keys=True))
 print(json.dumps({'direction':d,'common_periods':common,'specific_periods':specific},sort_keys=True))
