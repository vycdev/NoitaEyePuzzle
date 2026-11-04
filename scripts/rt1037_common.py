"""Independent CL puzzle red-team infrastructure. One serial numerical worker."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/cl_redteam_1037_20261104'
G = R / 'generated'
START = dt.datetime.fromisoformat('2026-11-04T23:35:53+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[k] = '1'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['TMPDIR'] = str(G / 'tmp')
os.environ['PYTHONPYCACHEPREFIX'] = str(G / 'cache')
(G / 'tmp').mkdir(parents=True, exist_ok=True)

def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def write(p, x):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(x, indent=2, sort_keys=True) + '\n')

def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()

def pin(p):
    p = Path(p)
    return dict(path=str(p), bytes=p.stat().st_size, sha256=sha(p))

def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    elapsed = (now - START).total_seconds()
    row = dict(stage=stage, utc=now.isoformat(), awake_seconds=elapsed,
               machine_seconds=elapsed, workers=1)
    with (R / 'CLOCK1037.jsonl').open('a') as f:
        f.write(json.dumps(row) + '\n')
    print(json.dumps(row), flush=True)
    assert elapsed < 200*60, '200_MACHINE_MINUTE_LIMIT'
    return row

def checkpoint(message):
    clock('checkpoint ' + message)
    owned = ['scripts/rt1037_*', 'results/cl_redteam_1037_20261104',
             'notes/CL_REDTEAM_20261104.md', 'notes/pending/step1037_IDEAS_ROWS.md']
    paths = [str(p.relative_to(ROOT)) for pattern in owned for p in ROOT.glob(pattern)]
    subprocess.run(['git', 'add', '--', *paths], cwd=ROOT, check=True)
    subprocess.run([PY, 'scripts/check_artifact_budget.py'], cwd=ROOT, check=True)
    subprocess.run(['git', 'commit', '-m', 'step1037 ' + message], cwd=ROOT, check=True)
    for _ in range(8):
        if subprocess.run(['git', 'push', 'origin', 'main'], cwd=ROOT).returncode == 0:
            return
        subprocess.run(['git', 'pull', '--rebase', 'origin', 'main'], cwd=ROOT, check=True)
    raise RuntimeError('concurrent push retries exhausted')
