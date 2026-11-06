"""Step1110 local deck-puzzle research utilities; one worker, local bulk only."""
import os
for _key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[_key]='1'
from pathlib import Path
import ast, collections, copy, datetime, hashlib, itertools, json, math, random, re, subprocess, sys, time
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/kt1110';R=ROOT/'results/ktier_1110_20261106'
START=datetime.datetime.fromisoformat('2026-11-06T06:58:16+00:00')
ANCHOR=time.monotonic();INITIAL=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),PYTHONDONTWRITEBYTECODE='1',PYTHONPYCACHEPREFIX=str(G/'cache'))
for _path in [G/'tmp',G/'cache',R]:_path.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(Path(p).read_text())
def write(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)
def clock(stage,**kw):
    elapsed=INITIAL+time.monotonic()-ANCHOR
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed,**kw)
    with (R/'CLOCK1110.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    assert elapsed<12600,'3.5 hour task cap'
    return elapsed
def checkpoint(label,extra=()):
    paths=[str(p.relative_to(ROOT)) for pat in ['scripts/kt1110_*','results/ktier_1110_20261106','notes/KTIER_20261106.md'] for p in ROOT.glob(pat)]
    subprocess.run(['git','add','--',*paths,*extra],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'-B','scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    subprocess.run(['git','-c','pack.threads=1','commit','-m','KTIER1110: '+label],cwd=ROOT,check=True)
    for _ in range(8):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    raise RuntimeError('Concurrent push retries exhausted')
