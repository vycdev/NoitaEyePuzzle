"""Exact-path receipts for the Noita puzzle job queue readiness task."""
import sys
sys.dont_write_bytecode = True
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/jobqueue_1056_20261105'
G = OUT/'generated'
PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'
START = '2026-11-05T06:51:30+00:00'

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()

def read(path):
    return json.loads(Path(path).read_text())

def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')
    tmp.replace(path)

def clock(stage, **kwargs):
    now = datetime.datetime.now(datetime.timezone.utc)
    elapsed = (now-datetime.datetime.fromisoformat(START)).total_seconds()
    row = dict(stage=stage, utc=now.isoformat(), awake_seconds=elapsed, **kwargs)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT/'CLOCK1056.jsonl').open('a') as f:
        f.write(json.dumps(row, sort_keys=True)+'\n')
    assert elapsed < 9000, '2.5-hour measured awake limit'
    print(json.dumps(row), flush=True)
    return row
