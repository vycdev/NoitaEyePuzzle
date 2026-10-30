"""Step 418 path adapter for the unchanged step 349 modules."""
import datetime
import hashlib
import importlib.util
import json
import os
import sys
import time
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parents[1]
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
os.environ['TMPDIR'] = str(ROOT / 'generated/tmp')
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'

def save(name, value):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def canon(seq):
    names = {}
    return tuple(names.setdefault(x, len(names)) for x in seq)

def clock(stage):
    start = json.loads((ROOT / 'generated/start.json').read_text())
    elapsed = time.monotonic() - start['monotonic']
    row = dict(stage=stage, utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), awake_seconds=elapsed, remaining_seconds=14400-elapsed)
    with (ROOT / 'generated/clock.jsonl').open('a') as f:
        f.write(json.dumps(row) + '\n')
    assert elapsed < 14400
    return row

def load(path, name):
    assert path == 'results/differential_crib_solver_20261029/model.py'
    spec = importlib.util.spec_from_file_location(name, ROOT / 'source/model.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def history():
    if str(ROOT / 'source') not in sys.path:
        sys.path.insert(0, str(ROOT / 'source'))
    # prefix imports two historical reporting-only helpers; N9 needs neither.
    # Fail closed if any executable path ever tries to use either helper.
    def unavailable(*args, **kwargs):
        raise RuntimeError('historical reporting helper outside step 418 scope')
    for name, attr in [('regression', 'metrics'), ('confidence', 'exact_pilot')]:
        if name not in sys.modules:
            shim = types.ModuleType(name)
            setattr(shim, attr, unavailable)
            sys.modules[name] = shim
    import posterior
    posterior.ROOT = ROOT
    return posterior
