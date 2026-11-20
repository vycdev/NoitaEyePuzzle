"""Run the Noita puzzle selector replay and predeclared calibration."""
from datetime import datetime, timezone
from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'generated/lb1513'
OUT = ROOT / 'results/langblind29b_1513_20261120'


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, value):
    tmp = path.with_suffix(path.suffix + '.writing')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    tmp.replace(path)


def pin(path):
    path = Path(path).resolve()
    with path.open('rb') as stream:
        return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                    bytes=path.stat().st_size, sha256=file_digest(stream, 'sha256').hexdigest())


def verify(spec):
    actual = pin(ROOT / spec['path'])
    assert actual['bytes'] == spec['bytes'] and actual['sha256'] == spec['sha256'], spec['path']
    return ROOT / spec['path']


def environment():
    for name, path in [('TMPDIR', 'tmp'), ('TMP', 'tmp'), ('TEMP', 'tmp'),
                       ('XDG_CACHE_HOME', 'cache'), ('PYTHONPYCACHEPREFIX', 'cache'),
                       ('CLANG_MODULE_CACHE_PATH', 'cache')]:
        os.environ[name] = str(WORK / path)
    for name in ('OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS',
                 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        os.environ[name] = '1'
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    sys.dont_write_bytecode = True


def clock():
    start = read(OUT / 'START.json')
    elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW) - start['awake_start']
    return dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(elapsed, 3),
                remaining_seconds=round(start['budget_seconds'] - elapsed, 3),
                free_bytes=shutil.disk_usage(ROOT).free)


def headroom(seconds=0):
    state = clock()
    if state['remaining_seconds'] < seconds or state['free_bytes'] < 6 * (1 << 30):
        raise RuntimeError(f'Insufficient time or disk space: {state}')


def checkpoint(name, **fields):
    payload = clock() | fields
    write(OUT / (name + '.json'), payload)
    print(f'{name} {fields["status"]} at {payload["awake_seconds"]:.1f}s', flush=True)
    return payload


def main():
    environment()
    from lb1513_replay import stage0
    from lb1513_select import stage1
    environment()  # An inherited import sets its own cache paths.

    stage = 'STAGE0'
    try:
        views = stage0()
        stage = 'STAGE1'
        stage1(views)
    except Exception as error:
        checkpoint(stage + '_ERROR', status='STOPPED', reason=f'{type(error).__name__}: {error}')
        raise


if __name__ == '__main__':
    main()
