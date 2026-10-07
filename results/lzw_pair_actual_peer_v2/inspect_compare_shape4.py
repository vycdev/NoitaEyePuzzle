import json
from pathlib import Path
b=json.loads(Path('results/lzw_pair_root_v1/ACTUAL_RESULT.json').read_text(encoding='utf-8'))['bodies']
r=b[0]
print(json.dumps({'body_name':r['body'],'forward_sample':r['forward'][:1],'reverse_sample':r['reverse'][:1]},sort_keys=True))
