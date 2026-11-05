"""Step 1054 puzzle research bookkeeping; no puzzle input read at import."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/marathon81_1054_20261105'; G=R/'generated'
for name in ('tmp','cache','books','inputs','answers','outputs'):
    (G/name).mkdir(parents=True,exist_ok=True)
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[name]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import json, hashlib, datetime as dt, time, subprocess, random, itertools, collections, re, math, ast
START=dt.datetime.fromisoformat('2026-11-05T06:20:17+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113]
ALPH='abcdefghijklmnopqrstuvwxyz '
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=sha(p))
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,conservative_machine_seconds=elapsed,**kw)
    with (R/'CLOCK1054.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    assert elapsed<11400,'190 machine minute ceiling, charging all elapsed time'
    return row
def checkpoint(message,shared=False):
    paths=['scripts/m81_1054_*','results/marathon81_1054_20261105','notes/MARATHON81_20261105.md']
    if shared:paths+=['notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending/*_IDEAS_ROWS.md']
    paths=[pattern for pattern in paths if list(ROOT.glob(pattern)) or subprocess.run(['git','ls-files','--error-unmatch',pattern],capture_output=True).returncode==0]
    subprocess.run(['git','add','-A','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    subprocess.run(['git','commit','-m','Step1054 Marathon81: '+message],check=True)
    for _ in range(12):
        if subprocess.run(['git','push','origin','main']).returncode==0:return
        subprocess.run(['git','pull','--rebase','origin','main'],check=True)
    raise RuntimeError('Concurrent push retry budget exhausted')
