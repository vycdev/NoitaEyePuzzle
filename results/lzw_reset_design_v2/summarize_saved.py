import json
from pathlib import Path
p=json.loads(Path('results/lzw_reset_design_v2/DESIGN_RESULT.json').read_text(encoding='utf-8'))
s=p['body_direction_pair_reset_analysis']
out={}
for direction in ('forward','reverse'):
    bodies=s[direction]
    out[direction]={name:{'repeat_types':v['repeated_pair_types'],'intervals':len(v['conflict_intervals']),'min_resets':v['minimum_internal_reset_count'],'witness':v['one_minimum_boundary_set']} for name,v in bodies.items()}
    out[direction+'_periodic']={k:v for k,v in s[direction+'_periodic'].items() if k!='period_summaries'}
    out[direction+'_sum_resets']=sum(v['minimum_internal_reset_count'] for v in bodies.values())
print(json.dumps({'synthetic':p['synthetic_controls'],'actual_certificate_summary':out},sort_keys=True))
