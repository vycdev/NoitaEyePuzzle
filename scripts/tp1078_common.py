"""Owned step1078 puzzle tail pilot: serial numerical work and durable receipts."""
import os, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/tail_pilot_1078_20261105'; G=ROOT/'generated/tp1078'
for p in [R,G,G/'tmp',G/'cache',G/'inputs',G/'outputs']:p.mkdir(parents=True,exist_ok=True)
def environment():
    for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
    os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
environment()
import ast, collections, copy, ctypes as C, datetime as dt, hashlib, json, math, random, re, shutil, subprocess, time
START=dt.datetime.fromisoformat('2026-11-05T15:56:07+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
TAIL=ROOT/'results/m69run_1059_20261105'; CP=ROOT/'results/copy_premise_1072_20261105'; OLD=ROOT/'results/m69c_989_20261103'
L=[98,102,117,101,136,123,118,119,113]; OFF=[sum(L[:i])for i in range(9)]; ABC='abcdefghijklmnopqrstuvwxyz '
def read(p):return json.loads(Path(p).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),sha256=sha(p),bytes=p.stat().st_size)
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n');os.replace(tmp,p)
def elapsed():return (dt.datetime.now(dt.timezone.utc)-START).total_seconds()
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);s=(now-START).total_seconds();x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=s,**kw)
    with(R/'CLOCK1078.jsonl').open('a')as f:f.write(canon(x)+'\n')
    print(canon(x),flush=True);assert s<12600,'3.5h hard limit';return s
def definitions(path,names,extra=None):
    ns=dict(globals());ns.update(extra or {});nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
    assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns);return ns
def checkpoint(message,paths):
    subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','-c','pack.threads=1','commit','-m',message],cwd=ROOT,check=True)
    for _ in range(16):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    raise RuntimeError('push retry limit')
