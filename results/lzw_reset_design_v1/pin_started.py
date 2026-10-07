import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
out=Path('results/lzw_reset_design_v1')
payload={
  'protocol':'lzw_reset_design_v1',
  'status':'STARTED',
  'source':'design.py',
  'source_sha256':hashlib.sha256((out/'design.py').read_bytes()).hexdigest(),
  'menu':'MENU.json',
  'menu_sha256':hashlib.sha256((out/'MENU.json').read_bytes()).hexdigest(),
  'root_certificate_source':'results/lzw_pair_root_v1/ACTUAL_RESULT.json',
  'root_fields_allowed':'first top-level bodies array only; body, forward, reverse, pair, positions, length certificate fields; parser stops exactly at closing bracket',
  'prohibited':'No actual snapshot/input, raw corpus, ninth message, private fixture, source book, or other result field may be accessed.',
  'synthetic_menu':{'alphabet':[0,1],'lengths':[1,7],'enumerate_every_sequence_and_every_internal_boundary_subset':True},
  'created_utc':datetime.now(timezone.utc).isoformat()
}
with (out/'STARTED.json').open('x',encoding='utf-8',newline='\n') as f:
  json.dump(payload,f,indent=2,sort_keys=True);f.write('\n')
print(json.dumps({'source_sha256':payload['source_sha256'],'menu_sha256':payload['menu_sha256']},sort_keys=True))
