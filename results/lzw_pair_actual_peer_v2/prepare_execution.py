import hashlib
import json
from pathlib import Path
out = Path('results/lzw_pair_actual_peer_v2')
started = json.loads((out / 'STARTED.json').read_text(encoding='utf-8'))
for filename, field in [('screen.py', 'source_sha256'), ('MENU.json', 'menu_sha256')]:
    digest = hashlib.sha256((out / filename).read_bytes()).hexdigest()
    if digest != started[field]:
        raise SystemExit(f'Pinned {filename} hash mismatch; refusing execution record')
payload = {
    'protocol': 'lzw_pair_actual_peer_v2',
    'status': 'EXECUTION_AUTHORIZED',
    'command': 'python results/lzw_pair_actual_peer_v2/screen.py',
    'expected_input_sha256': started['expected_input_sha256'],
    'source_sha256': started['source_sha256'],
    'menu_sha256': started['menu_sha256'],
    'input_access': 'This record is created before the screen driver reads or hashes the input.',
    'schema_repair_authorized': False,
    'created_utc': __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat()
}
with (out / 'EXECUTION.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write('\n')
print(json.dumps({'execution_record': 'created', 'status': payload['status']}, sort_keys=True))
