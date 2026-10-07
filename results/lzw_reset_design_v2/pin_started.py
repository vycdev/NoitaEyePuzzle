import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
out=Path('results/lzw_reset_design_v2')
payload={
  'protocol':'lzw_reset_design_v2',
  'status':'STARTED',
  'source':'design.py',
  'source_sha256':hashlib.sha256((out/'design.py').read_bytes()).hexdigest(),
  'menu':'MENU.json',
  'menu_sha256':hashlib.sha256((out/'MENU.json').read_bytes()).hexdigest(),
  'root_certificate_source':'results/lzw_pair_root_v1/ACTUAL_RESULT.json',
  'root_read_scope':'complete saved certificate JSON authorized by parent; no actual snapshot/source input access',
  'synthetic_controls_frozen_before_execution':{
    'alphabet':[0,1],
    'lengths_inclusive':[1,7],
    'all_strings_and_all_internal_boundary_subsets':True,
    'checks':['interval-hitting iff direct segmentation pair uniqueness','greedy minimum equals exhaustive minimum','cross-reset example']
  },
  'provenance':'v1 preserved; its parser stopped before extracting certificates because bodies was not the first key. v2 uses the explicitly authorized complete saved certificate JSON read; synthetic controls run before certificate calculations.',
  'created_utc':datetime.now(timezone.utc).isoformat()
}
with (out/'STARTED.json').open('x',encoding='utf-8',newline='\n') as f:
  json.dump(payload,f,indent=2,sort_keys=True);f.write('\n')
print(json.dumps({'source_sha256':payload['source_sha256'],'menu_sha256':payload['menu_sha256']},sort_keys=True))
