import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
out=Path('results/lzw_reset_design_v1')
started=json.loads((out/'STARTED.json').read_text(encoding='utf-8'))
for filename,field in [('design.py','source_sha256'),('MENU.json','menu_sha256')]:
  if hashlib.sha256((out/filename).read_bytes()).hexdigest()!=started[field]:
    raise SystemExit('Pinned source/menu mismatch; refusing execution')
payload={
  'protocol':'lzw_reset_design_v1',
  'status':'EXECUTION_AUTHORIZED',
  'command':'python results/lzw_reset_design_v1/design.py',
  'source_sha256':started['source_sha256'],
  'menu_sha256':started['menu_sha256'],
  'root_certificate_source':started['root_certificate_source'],
  'root_read_scope':started['root_fields_allowed'],
  'synthetic_only_execution_menu':started['synthetic_menu'],
  'created_utc':datetime.now(timezone.utc).isoformat()
}
with (out/'EXECUTION.json').open('x',encoding='utf-8',newline='\n') as f:
  json.dump(payload,f,indent=2,sort_keys=True);f.write('\n')
print(json.dumps({'execution_record':'created','status':payload['status']},sort_keys=True))
