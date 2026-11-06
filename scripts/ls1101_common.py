"""Step 1101 puzzle research: owned storage and a single numerical worker."""
import os, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/latentsupport_1101_20261106'
G = ROOT/'generated/ls1101'
for p in (R, G, G/'tmp', G/'cache'):
    p.mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n!.gitignore\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS',
          'UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')
import ast, collections, copy, datetime as dt, hashlib, itertools, json, math
import random, re, subprocess, time
START = dt.datetime.fromisoformat('2026-11-06T03:24:53+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
OFF = [sum(L[:i]) for i in range(9)]
ABC = 'abcdefghijklmnopqrstuvwxyz '
OLD = ROOT/'results/joint_long_964_20261103'
def read(p): return json.loads(Path(p).read_text())
def canon(x): return json.dumps(x, sort_keys=True, separators=(',',':'), allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576), b''): h.update(b)
    return h.hexdigest()
def pin(p):
    p = Path(p)
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
                bytes=p.stat().st_size, sha256=sha(p))
def write(p, x):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    q = p.with_suffix(p.suffix+'.tmp')
    with q.open('w') as f:
        f.write(json.dumps(x, sort_keys=True, indent=2, allow_nan=False)+'\n')
        f.flush(); os.fsync(f.fileno())
    os.replace(q, p)
def clock(stage, **kw):
    now = dt.datetime.now(dt.timezone.utc); s = (now-START).total_seconds()
    x = dict(stage=stage, utc=now.isoformat(), charged_awake_seconds=s, **kw)
    with (R/'CLOCK1101.jsonl').open('a') as f: f.write(canon(x)+'\n')
    print(canon(x), flush=True)
    assert s < 12600, '3.5 hour hard limit'
    return s
def status(stage):
    p = subprocess.run(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],
                       text=True, capture_output=True, check=True)
    with (R/'STATUS1101.jsonl').open('a') as f:
        f.write(canon(dict(stage=stage, utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                           status=p.stdout.strip()))+'\n')
    return p.stdout.strip()
def definitions(path, names, extra=None):
    ns = dict(globals()); ns.update(extra or {})
    nodes = [n for n in ast.parse(Path(path).read_text()).body
             if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'), ns)
    return ns
