"""Step 924 only: local clocks, input pins and conservative serial accounting."""
import os, sys, json, hashlib, datetime, time, math, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / 'results/joint_longrun_962_20261103'
G = D / 'generated' / 'formal'
START = datetime.datetime.fromisoformat('2026-11-03T04:29:22+00:00')
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
             'UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
sys.dont_write_bytecode = True
for p in (D, G, G/'tmp', G/'cache', G/'inputs', G/'answers', G/'outputs', G/'books'):
    p.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')
L = [98,102,117,101,136,123,118,119,113]
OFF = [sum(L[:i]) for i in range(9)]
ABC = 'abcdefghijklmnopqrstuvwxyz '
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)
def read(p): return json.loads(Path(p).read_text())
def write(p, x):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    q = p.with_suffix(p.suffix+'.tmp')
    q.write_text(json.dumps(x, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)+'\n')
    q.replace(p)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def pin(p):
    p=Path(p); b=p.read_bytes()
    return dict(path=str(p), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def load(name, p):
    spec=importlib.util.spec_from_file_location(name,p)
    m=importlib.util.module_from_spec(spec); sys.modules[name]=m; spec.loader.exec_module(m)
    os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'))
    return m
def clock(stage, **kw):
    now=datetime.datetime.now(datetime.timezone.utc)
    s=(now-START).total_seconds()
    row=dict(stage=stage, utc=now.isoformat(), awake_seconds=s, **kw)
    with (D/'CLOCK.jsonl').open('a') as f: f.write(canon(row)+'\n')
    print(canon(row), flush=True)
    assert s<12600, '3.5 hour cap'
    return row
def used():
    p=D/'MACHINE.jsonl'
    return sum(json.loads(x)['seconds'] for x in p.read_text().splitlines()) if p.exists() else 0.
def charge(stage, seconds):
    total=used()+seconds
    with (D/'MACHINE.jsonl').open('a') as f:
        f.write(canon(dict(stage=stage, seconds=seconds, total_seconds=total))+'\n')
    assert total<=9000, '150 numerical machine minute cap'
def timed(stage, fn):
    tic=time.monotonic()
    try: return fn()
    finally: charge(stage, time.monotonic()-tic)
def maps(k):
    out=[]
    for row in k['swaps']:
        a=list(range(k['N']))
        for x,y in row: a[x],a[y]=a[y],a[x]
        out.extend(a)
    return out
PH=load('physical924',ROOT/'results/crib_rung_20261102/independent916.py')
KEY=load('sampler924',ROOT/'results/crib_rung_20261102/pins/sampler867.py')
FORM=read(ROOT/'results/crib_rung_20261102/FORM.json')
