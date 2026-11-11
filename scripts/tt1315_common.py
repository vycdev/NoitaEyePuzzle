"""TCTIME43 practice-puzzle storage; one local worker, no Eye inputs."""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast, collections, datetime as dt, hashlib, html, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=Path(os.environ.get('TT1315_STORAGE',ROOT/'generated/tt1315'))
R=Path(os.environ.get('TT1315_RECEIPTS',ROOT/'results/tctime43_1315_20261111'))
START=dt.datetime.fromisoformat('2026-11-11T10:52:13+00:00');LIMIT=10800
PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for d in ('tmp','cache','inputs','answers','outputs','books'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','normalize','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw))
    if not os.environ.get('TT1315_LONGJOB'):assert elapsed<LIMIT,'THREE_HOUR_LIMIT'
    if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed

def checkpoint(label):
    elapsed=clock('checkpoint_'+label)
    event('STAGES',dict(stage=label,charged_awake_seconds=elapsed))
    print(json.dumps(dict(checkpoint=label,utc=utc(),charged_seconds=elapsed)),flush=True)
