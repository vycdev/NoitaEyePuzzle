import json
from pathlib import Path
x=json.loads(Path('scratch/variable_unit_template_solver_v1/controls_result.json').read_text(encoding='utf-8'))
print('top_keys',sorted(x))
for k,v in x.items():
 if isinstance(v,list):print(k,'count',len(v),'example_keys',sorted(v[0]) if v and isinstance(v[0],dict) else type(v[0]).__name__ if v else None)
