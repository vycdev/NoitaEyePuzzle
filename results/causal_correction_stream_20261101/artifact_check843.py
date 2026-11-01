"""Delivery-only metadata/pin audit. No construction, decoding, or science."""
print('DELIVERY_AUDIT_ENTRY843', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import json
import hashlib
import subprocess
import runpy
from pathlib import Path
D = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
pins = json.loads((D/'FROZEN_PINS.json').read_text())
for name, pin in pins['files'].items():
    raw = (D/name).read_bytes()
    assert len(raw) == pin['bytes']
    assert hashlib.sha256(raw).hexdigest() == pin['sha256']
paths = subprocess.check_output(['git', 'diff', '--cached', '--name-only', '-z']).decode().split('\0')
for path in filter(None, paths):
    assert (path.startswith('results/causal_correction_stream_20261101/') or
            path == 'notes/CAUSAL_CORRECTION_STREAM_20261101.md' or
            path == 'notes/pending/step843_IDEAS_ROWS.md'), path
print('PASS: original scientific pins unchanged; staged paths owned.', flush=True)
runpy.run_path(str(D.parents[1]/'scripts/check_artifact_budget.py'), run_name='__main__')
