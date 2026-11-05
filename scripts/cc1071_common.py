"""Step 1071 copy-core experiment; one numerical worker, owned writes only."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/copy_cores_1071_20261105'
G = ROOT/'generated/cc1071'
for d in [R, G, G/'tmp', G/'cache', G/'books', G/'inputs', G/'answers', G/'outputs']:
    d.mkdir(parents=True, exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, copy, ctypes, datetime as dt, hashlib, itertools, json, random, re, shutil, subprocess, time, unicodedata, urllib.request
START = dt.datetime.fromisoformat('2026-11-05T13:03:05+00:00')
PACKET_SHA = '92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
L = [98,102,117,101,136,123,118,119,113]
OLD = ROOT/'results/redteam_invariant_1065_20261105'
LANE2 = ROOT.with_name('NoitaEyePuzzle-lane2')
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def canon(x): return json.dumps(x, sort_keys=True, separators=(',',':'), ensure_ascii=False, allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p); return dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);m=(now-START).total_seconds()/60
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_machine_minutes=m,**kw)
    with (R/'CLOCK1071.jsonl').open('a') as f:f.write(canon(row)+'\n')
    print(canon(row),flush=True);assert m<200,'200-minute total limit';return m
def definitions(path,names,scope):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),scope)
def checkpoint(message,paths):
    subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','-c','pack.threads=1','commit','-m',message],cwd=ROOT,check=True)
    for attempt in range(8):
        p=subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT)
        if not p.returncode:return subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    raise RuntimeError('Push retries exhausted')
