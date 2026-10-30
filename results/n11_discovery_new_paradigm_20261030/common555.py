"""Step555 local clocks and read-only historical module adapter."""
import datetime
import hashlib
import importlib.util
import json
import os
import sys
import time
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parent / 'ciphertext_only_n11_constraint_discovery_20261030'
sys.path.append(str(PRIOR))
sys.path.append(str(ROOT.parent / 'ciphertext_only_n11_lazy_path_discovery_20261030'))
sys.path.append(str(ROOT.parent / 'ciphertext_only_n11_v5_pruning_20261030'))
REPO = ROOT.parents[1]
FROZEN = REPO / 'results/ciphertext_only_n9_v4_20261030'
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
os.environ['TMPDIR'] = str(ROOT / 'generated/tmp')
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
sys.dont_write_bytecode = True

def save(name, value):
    p = ROOT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n')

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def canon(seq):
    names = {}
    return tuple(names.setdefault(x,len(names)) for x in seq)

def clock(stage):
    start = json.loads((ROOT/'START.json').read_text())
    elapsed = time.monotonic()-start['monotonic']
    row = dict(stage=stage, utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               awake_seconds=elapsed, remaining_seconds=14400-elapsed)
    with (ROOT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')
    assert elapsed < 14400, 'four-hour hard cap'
    return row

def load(path,name):
    assert path == 'results/differential_crib_solver_20261029/model.py'
    spec = importlib.util.spec_from_file_location(name, REPO/path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def history():
    # Only unused reporting imports are shimmed, exactly as in step418.
    def unavailable(*args,**kwargs):
        raise RuntimeError('historical reporting helper outside step425 scope')
    for name,attr in [('regression','metrics'),('confidence','exact_pilot')]:
        if name not in sys.modules:
            shim = types.ModuleType(name)
            setattr(shim,attr,unavailable)
            sys.modules[name] = shim
    p = str(REPO/'results/full_partition_scaling_20261029')
    if p not in sys.path:
        sys.path.append(p)
    import posterior
    posterior.ROOT = ROOT
    return posterior

def install():
    sys.modules['common'] = sys.modules[__name__]
    sys.modules['common517'] = sys.modules[__name__]
    sys.modules['common476'] = sys.modules[__name__]
    sys.modules['common463'] = sys.modules[__name__]
    if str(FROZEN) not in sys.path:
        sys.path.append(str(FROZEN))
