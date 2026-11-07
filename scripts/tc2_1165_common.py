"""Owned serial puzzle research bookkeeping; imports never open Eye inputs."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.environ['PATH']='/Users/vycdev/eyeloop/venv/bin:'+os.environ['PATH']
G = ROOT / 'generated/tc2_1165'
R = ROOT / 'results/tc2dec_1165_20261107'
for p in (G, R, G/'tmp', G/'cache', G/'books', G/'inputs', G/'answers', G/'outputs'):
    p.mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE','POLARS_MAX_THREADS','RAYON_NUM_THREADS'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')
import ast, collections, datetime as dt, functools, hashlib, itertools, json, math, random, re, subprocess, time
START = dt.datetime.fromisoformat('2026-11-07T04:23:10+00:00')
DEADLINE = START + dt.timedelta(hours=3.5)
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
TREE = [(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i,j in itertools.combinations(range(9),2)]
def write(p, x):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(x, indent=2, sort_keys=True, allow_nan=False)+'\n')
def read(p): return json.loads(Path(p).read_text())
def pin(p):
    p = Path(p)
    return dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path, names, ns):
    nodes = [n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
def clock(stage, **extra):
    now = dt.datetime.now(dt.timezone.utc)
    row = dict(stage=stage, utc=now.isoformat(), awake_seconds=(now-START).total_seconds(), deadline=DEADLINE.isoformat(), numerical_workers_limit=2, **extra)
    with (R/'CLOCK1165.jsonl').open('a') as f: f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    assert now < DEADLINE, 'HARD_3_5_HOUR_CAP'
    return (DEADLINE-now).total_seconds()
def framing(pt):
    assert list(map(len,pt)) == L
    for i,j,n in TREE:
        assert pt[i][:n] == pt[j][:n] and pt[i][n] != pt[j][n]

def memory(stage):
    raw=subprocess.check_output(['vm_stat'],text=True)
    row=dict(stage=stage,utc=dt.datetime.now(dt.timezone.utc).isoformat(),vm_stat=raw,solver_memory_cap_MiB=6144)
    with (R/'MEMORY1165.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    return row
