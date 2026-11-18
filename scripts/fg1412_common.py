"""Frozen framing and path checks for the fresh 7/16 Noita puzzle gate."""
import hashlib
import os
import subprocess
from pathlib import Path

from lb1394_common import (
    FLOOR, LENGTHS, PREFIXES, READERS, ROOT, awake, free_disk, load, pin, utc, verify_pin, write,
)

RECEIPTS = ROOT / 'results/freshgate716c_1412_20261118'
BULK = RECEIPTS / 'generated'
INTAKE = BULK / 'intake'
UPSTREAM = ROOT / 'results/longbudget_1394_20261117'
PRIOR = ROOT / 'results/freshgate716b_1398_20261118'
JOB_NAME = 'freshgate716c_1412_20261118'
JOB = ROOT / f'results/{JOB_NAME}/generated'
CASES = ('en0', 'en1', 'fi0', 'fi1', 'null_en0')
CUTOFFS = (1200, 3600, 7200, 14400)
BUDGET = CUTOFFS[-1]
TOTAL, MIN_CORRECT, MIN_PLANTS = sum(LENGTHS), 1007, 3
HARD_SECONDS = 9000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def own_environment(base):
    for name in ('tmp', 'cache'):
        (base / name).mkdir(parents=True, exist_ok=True)
    for var in ('TMPDIR', 'TMP', 'TEMP'):
        os.environ[var] = str(base / 'tmp')
    os.environ['XDG_CACHE_HOME'] = str(base / 'cache')
    os.environ['CLANG_MODULE_CACHE_PATH'] = str(base / 'cache/clang')
    for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        os.environ[name] = '1'


def stage_receipt(name, **fields):
    elapsed = awake() - load(RECEIPTS / 'START.json')['start_awake']
    write(RECEIPTS / f'{name}.json', dict(utc=utc(), awake_seconds=elapsed,
                                         free_bytes=free_disk(), **fields))
    if elapsed >= HARD_SECONDS:
        raise TimeoutError('Step 1412 reached 9,000 measured awake seconds')
    return HARD_SECONDS - elapsed


def branch(argv, *, root=ROOT, limit=30):
    return subprocess.check_output(['git', *argv], cwd=root, timeout=limit)


def committed(path, ref='HEAD'):
    rel = path.relative_to(ROOT)
    require(hashlib.sha256(branch(['show', f'{ref}:{rel}'])).hexdigest() == pin(path)['sha256'],
            f'{rel} differs from {ref}')


def runtime_packet(source, target, budget, language, assets, *, enum_limit=0, node_limit=0):
    lines = source.read_text().splitlines()
    header = lines[0].split()
    header[3:5] = str(budget), str(enum_limit)
    lines[0] = ' '.join(header)
    lines[-6] = str((assets / f'lm_{language}.bin').relative_to(ROOT))
    lines[-3] = str((assets / f'S_{language}.bin').relative_to(ROOT))
    lines[-1] = f'- {node_limit} frequent'
    target.write_text('\n'.join(lines) + '\n')
