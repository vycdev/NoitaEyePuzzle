"""Task-owned IO, clock, source pins and strict scientific product manifests."""
import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GENERATED = ROOT / 'generated'
START = '2026-10-30T04:25:33+00:00'
CAP = 14400
RESERVE = 1200
SCIENTIFIC = ['common.py', 'exporter.py', 'path_reference.py', 'carriers.py',
              'whole_word_reference.py', 'span_reference.py', 'calculation.py',
              'pipeline.py', 'development.py', 'reporting.py', 'run.py', 'reconstruct.py']


def dump(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + '\n')


def load(path):
    return json.loads(path.read_text())


def blob(path):
    data = path.read_bytes()
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def utc():
    return datetime.now(timezone.utc).isoformat()


def elapsed():
    return (datetime.now(timezone.utc)-datetime.fromisoformat(START)).total_seconds()


def clock(stage, event, delivery=False):
    row = dict(stage=stage, event=event, utc=utc(), charged_awake_seconds=elapsed(),
               remaining_seconds=CAP-elapsed(), delivery_reserve_seconds=RESERVE)
    with (ROOT / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row, sort_keys=True)+'\n')
    assert elapsed() < CAP-(0 if delivery else RESERVE), 'hard clock / delivery reserve'
    return row


def empty(tag):
    assert tag and all(c.isalnum() or c == '_' for c in tag)
    out = GENERATED / tag
    out.mkdir(parents=True, exist_ok=False)
    return out


def pins(directory, names):
    return {name: blob(directory/name) for name in names}


def verify_sources():
    source = load(ROOT/'SOURCE_PINS.json')
    for path, expected in source['read_only'].items():
        assert blob(Path(path)) == expected, 'source changed: '+path
    if (ROOT/'FREEZE.json').exists():
        assert blob(ROOT/'SOURCE_PINS.json') == load(ROOT/'FREEZE.json')['source_pins']
        for name, expected in load(ROOT/'FREEZE.json')['scientific_code'].items():
            assert blob(ROOT/name) == expected, 'frozen code changed: '+name
        assert blob(ROOT/'PROTOCOL.json') == load(ROOT/'FREEZE.json')['protocol']


def manifest(out):
    return {str(p.relative_to(out)): blob(p) for p in sorted(out.rglob('*')) if p.is_file()}


def compare(reference, rebuilt):
    a, b = manifest(reference), manifest(rebuilt)
    bad = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    assert not bad, 'rebuild differences: '+str(bad[:10])
    return dict(files=len(a), differences=bad)


def sequential_environment():
    for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
                 'NUMEXPR_NUM_THREADS', 'MKL_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
        os.environ[name] = '1'
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    os.environ['TMPDIR'] = str(GENERATED)
