"""Step206 serial I/O, clock and authenticated Step200 loader reuse."""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import sys
sys.dont_write_bytecode = True
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
GEN = OUT / 'generated'
OLD = ROOT / 'results/tc_joint_tail_depth_20261029'
START = dt.datetime(2026, 10, 29, 16, 53, 41, tzinfo=dt.timezone.utc)
ANCHOR = time.monotonic()


def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    charged = max((now - START).total_seconds(), time.monotonic() - ANCHOR)
    row = dict(stage=stage, utc=now.isoformat(), charged_seconds=charged,
               remaining_seconds=10800-charged)
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')
    print(json.dumps(row), flush=True)
    assert charged < 10800, 'three-hour cap'
    return row


def read(path):
    return json.loads(Path(path).read_text())


def pin(path):
    p = Path(path)
    assert '/scratch/' not in str(p)
    b = p.read_bytes()
    return dict(path=str(p), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def legacy():
    # Authenticate before executing the historical input/coordinate definitions.
    pins = read(OLD/'CODE_PINS.json')
    for name in ('study.py', 'depth.py'):
        expected = next(p for p in pins if p['path'] == name)
        actual = pin(OLD/name)
        assert all(actual[k] == expected[k] for k in ('bytes', 'sha256'))
    sys.path.insert(0, str(OLD))
    spec = importlib.util.spec_from_file_location('step200_pinned_loader', OLD/'study.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(name, data):
    module = legacy()
    (OUT/name).write_text(json.dumps(module.clean(data), indent=2, allow_nan=False)+'\n')


TB3_COHORTS = ('tc_late_onset|confirm|TB3|none',
               'tc_be3_redteam|confirm|TB3|none',
               'tb3_fresh_shape_marginals|fresh|TB3|none')
O3 = 'aux155|O3'
Q4 = 'marathon13|screen|Q4|original'


def groups():
    import collections
    import math
    g = collections.defaultdict(list)
    for line in (GEN/'vectors.jsonl').open():
        r = json.loads(line)
        r['vector'] = [math.inf if a == '+Infinity' else a for a in r['vector']]
        g[r['cohort']].append(r)
    return g


def selected_reference(g):
    import numpy as np
    L = legacy()
    cohorts = read(OUT/'REFERENCE.json')['binding_cohorts']
    rows = sorted([r for k in cohorts for r in g[k]], key=lambda r:(r['cohort'], r['trial']))
    x, good = L.matrix(rows)
    assert len(x) == read(OUT/'REFERENCE.json')['complete_n']
    return np.asarray(x), good


def check_policy():
    assert pin(OUT/'PROTOCOL.md')['sha256'] == read(OUT/'PILOT_REGISTRATION.json')['protocol_sha256']
