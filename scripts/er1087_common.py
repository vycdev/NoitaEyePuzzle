"""Task-owned receipts and a shared blocking two-slot numerical launcher."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/embed_rebuild_1087_20261105'
G = ROOT/'generated/er1087'
for p in [R, G, G/'tmp', G/'cache', G/'slots', G/'inputs', G/'outputs']:
    p.mkdir(parents=True, exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
import ast, collections, contextlib, datetime as dt, fcntl, hashlib, itertools, json, math, random, re, subprocess, time
START = dt.datetime.fromisoformat('2026-11-05T22:12:05+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
PACKET_SHA = '92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def canon(x): return json.dumps(x, sort_keys=True, separators=(',',':'), ensure_ascii=False, allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576), b''): h.update(b)
    return h.hexdigest()
def pin(p):
    p=Path(p)
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p), bytes=p.stat().st_size, sha256=sha(p))
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def clock(stage, **kw):
    now=dt.datetime.now(dt.timezone.utc); seconds=(now-START).total_seconds()
    x=dict(stage=stage,utc=now.isoformat(),awake_seconds=seconds,**kw)
    with (R/'CLOCK1087.jsonl').open('a') as f:f.write(canon(x)+'\n')
    print(canon(x),flush=True)
    return seconds
@contextlib.contextmanager
def slot():
    # Serialize slot allocation, then block on one of two locks. No polling.
    # All calls currently serial; alternating slots also supports two callers.
    with (G/'slots/allocator').open('a+') as allocator:
        fcntl.flock(allocator,fcntl.LOCK_EX)
        allocator.seek(0); raw=allocator.read().strip(); k=int(raw or '0')%2
        allocator.seek(0);allocator.truncate();allocator.write(str(k+1));allocator.flush()
        handle=(G/f'slots/{k}.lock').open('a+')
        fcntl.flock(handle,fcntl.LOCK_EX)
        fcntl.flock(allocator,fcntl.LOCK_UN)
    try:yield
    finally:fcntl.flock(handle,fcntl.LOCK_UN);handle.close()
def numerical(args, **kw):
    with slot():return subprocess.run(args, **kw)
def checkpoint(message):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('er1087_*')]+[str(R.relative_to(ROOT))]
    for p in [ROOT/'notes/EMBEDREBUILD_20261105.md',ROOT/'notes/pending/step1087_IDEAS_ROWS.md']:
        if p.exists():paths.append(str(p.relative_to(ROOT)))
    subprocess.run(['git','add','--',*paths],check=True,cwd=ROOT)
    subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],check=True,cwd=ROOT)
    subprocess.run(['git','diff','--cached','--check'],check=True,cwd=ROOT)
    if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','Step1087: '+message],check=True,cwd=ROOT)
    for attempt in range(20):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:break
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,cwd=ROOT)
    else:raise RuntimeError('Concurrent delivery retries exhausted')
    return subprocess.check_output(['git','rev-parse','HEAD'],text=True,cwd=ROOT).strip()
def locate(rel):
    for root in [ROOT,ROOT.with_name('NoitaEyePuzzle')]:
        p=root/rel
        if p.exists():return p
    raise FileNotFoundError(rel)
