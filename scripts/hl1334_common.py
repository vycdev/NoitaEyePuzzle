"""Task-owned W4 puzzle bookkeeping; load frozen functions without import side effects."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
          'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, ctypes, datetime as dt, hashlib, html, itertools, json
import math, random, re, shutil, signal, subprocess, time, unicodedata
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/hl1334'
R = ROOT / 'results/heavylong_1334_20261116'
OLD = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/hw1321')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
NODES = [(2, [(0,1,2),(3,4,5,6,7,8)]), (5, [(3,),(4,6,7,8),(5,)]),
         (9, [(4,),(6,7,8)]), (20, [(6,),(7,),(8,)]), (24, [(0,),(1,),(2,)])]
for d in ('tmp', 'cache', 'inputs', 'answers', 'outputs', 'books'):
    (G / d).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),
                  PYTHONDONTWRITEBYTECODE='1')

def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def read(path):
    return json.loads(Path(path).read_text())

def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.tmp.' + str(os.getpid()))
    temp.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False,
                               allow_nan=False) + '\n')
    os.replace(temp, path)

def pin(path):
    path = Path(path)
    raw = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def event(name, value):
    with (R / (name + '.jsonl')).open('a') as f:
        f.write(json.dumps(dict(utc=utc(), **value)) + '\n')

def clock(stage, **extra):
    anchor = read(R/'START.json')
    elapsed = time.monotonic() - anchor['start_monotonic']
    free = shutil.disk_usage(ROOT).free
    event('CLOCK', dict(stage=stage, awake_seconds=elapsed, free_bytes=free, **extra))
    assert elapsed < 12600, 'TASK_AWAKE_LIMIT'
    assert free >= 6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed

def defs(path, names):
    tree = ast.parse(Path(path).read_text())
    nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))
             and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), globals())

# These function bodies are executed verbatim, including the original smoother,
# exhaustive W4 rounding, source geometry and certificate. Never import their
# old orchestration modules: their top levels would create historical storage.
defs(ROOT/'scripts/tq1283_common.py',
     {'normalize', 'readers', 'inverse', 'defect', 'keygen', 'encrypt', 'decrypt'})
defs(ROOT/'scripts/tq1283_child.py', {'native_input', 'parse'})
defs(ROOT/'scripts/tq1283_model.py', {'source', 'Union', 'lm_score'})
defs(ROOT/'scripts/hw1321_run.py',
     {'support', 'legal', 'certificate', 'move_enum', 'fullrow', 'wkey',
      'keyfile', 'loadkey', 'round_w4', 'setup_soft', 'priority'})
defs(ROOT/'scripts/hw1321_audit.py', {'physical'})
defs(ROOT/'scripts/hw1321_witnesses.py', {'projected'})

def numerical(args, log, timeout=120):
    """One numerical child; the caller does no numerical work while waiting."""
    with Path(log).open('w') as f:
        p = subprocess.Popen(list(map(str, args)), stdout=f, stderr=subprocess.STDOUT)
        event('CHILDREN', dict(event='launch', pid=p.pid, args=list(map(str, args))))
        try:
            rc = p.wait(timeout=timeout)
        finally:
            if p.poll() is None:
                p.kill()
            p.wait()
            event('CHILDREN', dict(event='reap', pid=p.pid, returncode=p.returncode))
    assert rc == 0, (args, Path(log).read_text()[-2000:])

def selected_grade(packet, answer, output):
    correct = sum(x == y for row, truth in zip(output['plaintext'], answer['plaintext'])
                  for x, y in zip(row, truth))
    cert = certificate(packet, output['key'], output['plaintext'])
    assert physical(packet, output['key'], output['plaintext']) == cert
    return dict(correct=correct,
                names=sum(x == y for x, y in zip(answer['key']['q'], output['key']['q'])),
                exact_moves=sum(x == y for x, y in zip(answer['key']['T'], output['key']['T'])),
                certificate=cert, passes_accuracy_and_physics=cert and correct >= 1007,
                objective=output['objective'], lm=output['lm'],
                reader_hits=output['reader_hits'], crib_hits=output['crib_hits'],
                proposals=output['proposals'])
