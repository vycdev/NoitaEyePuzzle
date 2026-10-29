"""Step 170 local paths, monotonic budget and pinned dependency access."""
import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import time

for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
OLD = REPO / 'results/differential_crib_solver_20261029'
PREVIOUS = REPO / 'results/soft_prior_crib_solver_20261029'
START_UTC = '2026-10-29T15:24:57+00:00'
CAP = 12600

def save(name, value):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def clock(stage):
    now = datetime.datetime.now(datetime.timezone.utc)
    path = ROOT / 'START.json'
    if not path.exists():
        elapsed = (now - datetime.datetime.fromisoformat(START_UTC)).total_seconds()
        save('START.json', {'utc': START_UTC, 'monotonic': time.monotonic() - elapsed,
                           'cap_awake_seconds': CAP, 'method': 'monotonic; Mac never sleeps per task'})
    start = json.loads(path.read_text())
    elapsed = time.monotonic() - start['monotonic']
    row = {'stage': stage, 'utc': now.isoformat(), 'monotonic': time.monotonic(),
           'awake_seconds': elapsed, 'remaining_seconds': CAP - elapsed}
    with (ROOT / 'CLOCK.jsonl').open('a') as stream:
        stream.write(json.dumps(row) + '\n')
    if elapsed >= CAP:
        raise RuntimeError('3.5 hour measured awake limit reached')
    return row

def load_old():
    spec = importlib.util.spec_from_file_location('step142_unchanged', OLD / 'model.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def verify_historical():
    pins = json.loads((PREVIOUS / 'MODULE_PINS.json').read_text())['files']
    for row in pins:
        assert digest(REPO / row['path']) == row['sha256'], row['path']
    seal = json.loads((PREVIOUS / 'PROTOCOL_V2_SEAL.json').read_text())
    assert digest(PREVIOUS / 'PROTOCOL_V2.json') == seal['sha256']
    for row in seal['implementation']:
        assert digest(PREVIOUS / row['path']) == row['sha256'], row['path']

def verify_pins():
    verify_historical()
    seal = ROOT / 'CODE_SEAL.json'
    if seal.exists():
        pins = json.loads(seal.read_text())
        for row in pins['files']:
            assert digest(ROOT / row['path']) == row['sha256'], row['path']
        for row in pins['module_files']:
            assert digest(row['path']) == row['sha256'], row['path']
