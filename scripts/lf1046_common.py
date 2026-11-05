"""Task-local Noita puzzle receipts; importing opens no Eye packet."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/leader_frame_1046_20261105'
G = R/'generated'
for folder in ('tmp','cache','books','tables','inputs','outputs','answers','vendor'):
    (G/folder).mkdir(parents=True, exist_ok=True)
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')
import json, hashlib, datetime as dt, time, subprocess, random, itertools, functools, collections, ast, re, resource, math
START = dt.datetime.fromisoformat('2026-11-05T02:24:04+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
SHAPE = [24,24,24,5,9,5,20,20,20]
ALPH = 'abcdefghijklmnopqrstuvwxyz '
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p);return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))
def append(p,x):
    with Path(p).open('a') as f:f.write(canon(x)+'\n')
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,conservative_machine_seconds=elapsed,**kw)
    append(R/'CLOCK1046.jsonl',row);print(canon(row),flush=True)
    assert elapsed<13200,'220 minute machine ceiling including closeout'
    return row
def definitions(path,names,ctx):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ctx)
def checkpoint(message):
    owned=['scripts/lf1046_*','results/leader_frame_1046_20261105','notes/LEADER_FRAME_20261105.md','notes/pending/step1046_IDEAS_ROWS.md']
    # Lane1may consume/remove this task's preliminary pending file during rebase.
    present=[str(p.relative_to(ROOT))for pattern in owned for p in ROOT.glob(pattern)]
    subprocess.run(['git','add','--',*present],cwd=ROOT,check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    subprocess.run(['git','commit','-m','Step1046 shared leader: '+message],cwd=ROOT,check=True)
    for _ in range(8):
        push=subprocess.run(['git','push','origin','main'],cwd=ROOT)
        if push.returncode==0:return
        subprocess.run(['git','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    raise RuntimeError('Eight concurrent push retries exhausted')
