import json
from pathlib import Path
b=json.loads(Path('results/lzw_pair_root_v1/ACTUAL_RESULT.json').read_text(encoding='utf-8'))['bodies']
print(json.dumps({'body_count':len(b),'row_types':[type(x).__name__ for x in b[:2]],'first_row_keys':sorted(b[0]) if b and isinstance(b[0],dict) else None,'first_row_values':{k:(type(v).__name__,len(v) if isinstance(v,(list,dict)) else None) for k,v in b[0].items() if k not in ('input','values','tokens')} if b and isinstance(b[0],dict) else None},sort_keys=True))
