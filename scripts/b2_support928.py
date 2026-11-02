"""Step928 paths, immutable dependency provisioning and local accounting."""
import datetime
import hashlib
import importlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/b2_eye_job_20261102'
G = R / 'generated'
MIRROR = G / 'runtime'
GATE_DIR = Path('results/small_key_longjob2_20261102')
D917 = Path('results/small_key_longjob_20261102')
JOB = Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-small_key_gate')
GATE_SHA = '73055a07ae39aa3f487bb73a426d106de742800a6c66f2880fb023815fc50bbd'
MANIFEST_SHA = 'dfa2d4c0ecfd6565dc453fd78f1ecdc6377bc82c28046ebfcb1edfe7af6efb23'
RULE_SHA = 'cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
START = datetime.datetime.fromisoformat('2026-11-02T18:46:55+00:00')
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
OFF = [sum(L[:i]) for i in range(9)]
TREE = [(i, j, 24 if i < 3 and j < 3 else 2 if i < 3 else
         20 if i >= 6 else 9 if i in (4, 6, 7, 8) and j in (4, 6, 7, 8) else 5)
        for i in range(9) for j in range(i + 1, 9)]
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
             'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
for directory in (G / 'tmp', G / 'cache'):
    directory.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G / 'tmp'), XDG_CACHE_HOME=str(G / 'cache'),
                  CLANG_MODULE_CACHE_PATH=str(G / 'cache/clang'),
                  PIP_CACHE_DIR=str(G / 'cache/pip'))


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canon(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canon(value).encode()).hexdigest()


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    with tmp.open('w') as out:
        out.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')
        out.flush()
        os.fsync(out.fileno())
    tmp.replace(path)


def clock(stage, **fields):
    elapsed = (datetime.datetime.now(datetime.timezone.utc) - START).total_seconds()
    assert elapsed < 10800, 'STEP928_THREE_HOUR_CAP'
    value = dict(stage=stage, utc=now(), awake_seconds=elapsed, **fields)
    with (R / 'CLOCK.jsonl').open('a') as out:
        out.write(canon(value) + '\n')
    print(canon(value), flush=True)


def charge(stage, seconds):
    path = R / 'MACHINE.jsonl'
    total = sum(json.loads(s)['seconds'] for s in path.read_text().splitlines()) if path.exists() else 0
    assert total + seconds <= 1800, 'STEP928_30_MACHINE_MINUTES'
    with path.open('a') as out:
        out.write(canon(dict(stage=stage, seconds=seconds, total_seconds=total + seconds)) + '\n')


def verify_package(require_build=True):
    pins = read(R / 'PINS.json')
    for name, expected in pins['files'].items():
        if name.startswith('/'):
            continue  # LONGJOB.md was pinned at build; not an operative runtime dependency.
        assert sha(ROOT / name) == expected, ('BUILD_BLOCKED', name)
    assert sha(ROOT / GATE_DIR / 'GATE.md') == GATE_SHA
    if require_build:
        freeze = read(R / 'BUILD_FREEZE.json')
        for name, expected in freeze['files'].items():
            assert sha(ROOT / name) == expected, ('BUILD_BLOCKED', name)
    return pins


def provision():
    """Copy authenticated source/data bytes; never run or modify historical files."""
    verify_package()
    freeze = read(ROOT / GATE_DIR / 'GATE_FREEZE.json')
    for name, expected in freeze['files'].items():
        target = MIRROR / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copyfile(ROOT / name, target)
        assert sha(target) == expected, ('MIRROR_CHANGED', name)
    a = MIRROR / D917 / 'generated'
    b = MIRROR / GATE_DIR / 'generated'
    for folder in (a, b, a / 'tmp', a / 'cache', b / 'tmp', b / 'cache'):
        folder.mkdir(parents=True, exist_ok=True)
    plan = a / 'pins/904/OPENINGS.json'
    if not (a / 'OPENINGS.json').exists():
        shutil.copyfile(plan, a / 'OPENINGS.json')
    assert sha(a / 'OPENINGS.json') == sha(plan)
    builds = [(a / 'pins/904/source759_904.cpp', a / 'source759.dylib'),
              (MIRROR / GATE_DIR / 'search918.cpp', b / 'search918.dylib'),
              (ROOT / 'results/small_key_gate2_20261102/detect759_904.cpp', a / 'detect759.dylib')]
    for source, target in builds:
        if not target.exists():
            subprocess.run(['clang++', '-O3', '-std=c++17', '-dynamiclib', str(source), '-o', str(target)], check=True)
    return a, b


def engine():
    """Imports byte-identical frozen code from the task-owned mirror."""
    sys.path.insert(0, str(MIRROR / GATE_DIR))
    sys.path.insert(0, str(MIRROR / D917))
    return importlib.import_module('engine918')
