"""COLRED puzzle research: task-local receipts and awake clock."""
import datetime, hashlib, json, os, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/colred_1197_20261108'
BULK = ROOT / 'generated/cr1197'
PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'
START = '2026-11-08T09:18:05+00:00'
THREAD_ENV = {k: '1' for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']}
os.environ.update(THREAD_ENV)
sys.dont_write_bytecode=True
os.environ.update({k:'1' for k in ['BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE']})
os.environ.update(TMPDIR=str(BULK/'tmp'),TMP=str(BULK/'tmp'),TEMP=str(BULK/'tmp'),
                  XDG_CACHE_HOME=str(BULK/'cache'),PIP_CACHE_DIR=str(BULK/'cache/pip'),
                  CLANG_MODULE_CACHE_PATH=str(BULK/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')

def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def dump(name, value):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / (name + '.json')
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    return p
def pin(path):
    p = Path(path)
    b = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)) if p.is_absolute() else str(p), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now = datetime.datetime.now(datetime.timezone.utc)
    elapsed = (now - datetime.datetime.fromisoformat(START)).total_seconds()
    row = dict(stage=stage, utc=now.isoformat(), elapsed_awake_upper_seconds=elapsed,
               clock='UTC elapsed, conservative awake bound under owner never-sleeps condition')
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / 'CLOCK1197.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(json.dumps(row), flush=True)
    if elapsed >= 12600: raise SystemExit('3.5-hour hard limit')
    return elapsed

def checkpoint(message):
    import subprocess
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('cr1197_*')]
    paths += ['results/colred_1197_20261108']
    paths += [p for p in ['notes/COLRED_20261108.md','notes/pending/step1197_IDEAS_ROWS.md'] if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
    subprocess.run([PYTHON,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','COLRED1197 '+message],cwd=ROOT,check=True)
    for _ in range(8):
        remaining=12600-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(START)).total_seconds()-10
        if remaining<1:raise RuntimeError('Hard task limit: commit saved locally; push not admitted')
        try:
            if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT,timeout=min(60,remaining)).returncode==0:return
        except subprocess.TimeoutExpired:pass
        remaining=12600-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(START)).total_seconds()-10
        if remaining<1:raise RuntimeError('Hard task limit while retrying push')
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True,timeout=min(60,remaining))
    raise RuntimeError('Push remains rejected after 8 rebases')
