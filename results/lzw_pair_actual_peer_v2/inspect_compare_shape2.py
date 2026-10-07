import json
from pathlib import Path
p=json.loads(Path('results/lzw_pair_root_v1/ACTUAL_RESULT.json').read_text(encoding='utf-8'))
b=p.get('bodies')
print(json.dumps({'bodies_type':type(b).__name__, 'bodies_names':sorted(b) if isinstance(b,dict) else None, 'body_types':({k:type(v).__name__ for k,v in b.items()} if isinstance(b,dict) else None), 'one_body_sample_keys':(sorted(next(iter(b.values()))) if isinstance(b,dict) and b and isinstance(next(iter(b.values())),dict) else None)},sort_keys=True))
