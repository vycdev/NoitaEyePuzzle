"""Task-local puzzle research bookkeeping; importing reads no puzzle input."""
import os
import sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/marathon82_1061_20261105'
G = R / 'generated'
for name in ('tmp', 'cache', 'inputs', 'answers', 'outputs', 'books'):
    (G / name).mkdir(parents=True, exist_ok=True)
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[name] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')
import json, hashlib, datetime as dt, time, subprocess, random, itertools, collections, re, math
START = dt.datetime.fromisoformat('2026-11-05T08:26:59+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
ALPH = 'abcdefghijklmnopqrstuvwxyz '
PACKET_SHA = '92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def read(p): return json.loads(Path(p).read_text())
def write(p, x):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x, sort_keys=True, indent=2, allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p = Path(p)
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
                bytes=p.stat().st_size, sha256=sha(p))
def clock(stage, **kw):
    now = dt.datetime.now(dt.timezone.utc); elapsed = (now-START).total_seconds()
    extra_path=R/'EXTRA_MACHINE1061.jsonl'
    extra=sum(json.loads(s)['seconds'] for s in extra_path.read_text().splitlines()) if extra_path.exists() else 0
    charged=elapsed+extra
    row = dict(stage=stage, utc=now.isoformat(), awake_seconds=elapsed,
               conservative_machine_seconds=charged, **kw)
    with (R/'CLOCK1061.jsonl').open('a') as f: f.write(json.dumps(row, sort_keys=True)+'\n')
    print(json.dumps(row), flush=True)
    assert charged < 12000, '200-minute conservative machine ceiling'
    if not stage.startswith('closeout'): assert charged < 10800, '20-minute closeout reserve'
    return row
def checkpoint(message):
    paths = ['scripts/m82_1061_*', 'results/marathon82_1061_20261105',
             'notes/MARATHON82_20261105.md', 'notes/pending/step1061_IDEAS_ROWS.md']
    paths = [p for p in paths if list(ROOT.glob(p))]
    subprocess.run(['git','add','--',*paths], check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'], check=True)
    subprocess.run(['git','diff','--cached','--check'], check=True)
    subprocess.run(['git','commit','-m','Step1061 Marathon82: '+message], check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode == 0: return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'], check=True)
    raise RuntimeError('Concurrent push retry allowance exhausted')
