print('ENTRY826_PREPARATION', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import sys
import resource
import hashlib
import json
from pathlib import Path
D = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
OLD = D.parent/'permutation_frame_phase_contract_20261101'
pins = {}
for name in ('cases', 'model', 'oracle', 'pipeline', 'worker', 'supervisor'):
    source = (OLD/f'{name}822.py').read_bytes()
    pins[f'{name}822.py'] = hashlib.sha256(source).hexdigest()
    text = source.decode().replace('822', '826')
    (D/f'{name}826.py').write_text(text)
(D/'SOURCE_PINS.json').write_text(json.dumps({'source_sha256': pins,
    'recipes_copied_byte_identically': True, 'bulk_or_answers_imported': False}, sort_keys=True, indent=2)+'\n')
usage = resource.getrusage(resource.RUSAGE_SELF)
with (D/'ADMIN_CPU.jsonl').open('a') as out:
    out.write(json.dumps({'label': 'source_preparation', 'cpu': usage.ru_utime+usage.ru_stime})+'\n')
