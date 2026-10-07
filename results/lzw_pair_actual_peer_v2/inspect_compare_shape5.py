import json
from pathlib import Path
b=json.loads(Path('results/lzw_pair_root_v1/ACTUAL_RESULT.json').read_text(encoding='utf-8'))['bodies']
for r in b:
  for d in ('forward','reverse'):
    if r[d]:
      print(json.dumps({'body_name':r['body'],'direction':d,'sample':r[d][:1]},sort_keys=True)); raise SystemExit
print('none')
