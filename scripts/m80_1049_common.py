"""Task-owned Noita puzzle bookkeeping. No scientific payload is read on import."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/marathon80_1049_20261105'
G = R/'generated'
for name in ('tmp','cache','books','inputs','answers','outputs','tables','vendor'):
    (G/name).mkdir(parents=True, exist_ok=True)
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[name] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),
                  PYTHONDONTWRITEBYTECODE='1')
import json, hashlib, datetime as dt, time, subprocess, random, itertools, functools, collections, ast, re, math
START = dt.datetime.fromisoformat('2026-11-05T04:08:07+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
OPEN = [24,24,24,5,9,5,20,20,20]
ALPH = 'abcdefghijklmnopqrstuvwxyz '
OWNED = ['scripts/m80_1049_*','results/marathon80_1049_20261105',
         'notes/MARATHON80_20261105.md','notes/pending/step1049_IDEAS_ROWS.md']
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
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,
             conservative_machine_seconds=elapsed,charge='All elapsed time; serial one-thread numerical work',**kw)
    append(R/'CLOCK1049.jsonl',row);print(canon(row),flush=True)
    assert elapsed < 12000, '200 machine minute conservative ceiling'
    assert elapsed < 12600, '210 awake minute ceiling'
    return row
def definitions(path,names,ctx):
    tree=ast.parse(Path(path).read_text())
    nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names), (path,names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ctx)
def locate(rel):
    p=Path(rel)
    if p.is_absolute() and p.is_file(): return p
    if p.is_absolute():
        s=str(p);rel=s[s.index('/results/')+1:]
    for lane in [2,1,*range(3,16)]:
        base=ROOT.with_name('NoitaEyePuzzle'+('' if lane==1 else '-lane'+str(lane)))
        p=base/rel
        if p.is_file():return p
    raise FileNotFoundError(rel)
def checkpoint(message):
    present=[str(p.relative_to(ROOT)) for pattern in OWNED for p in ROOT.glob(pattern)]
    subprocess.run(['git','add','--',*present],cwd=ROOT,check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    subprocess.run(['git','commit','-m','Step1049 Marathon80: '+message],cwd=ROOT,check=True)
    for _ in range(12):
        if subprocess.run(['git','push','origin','main'],cwd=ROOT).returncode==0:return
        subprocess.run(['git','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    raise RuntimeError('Concurrent push retry budget exhausted')
def pushed(p):
    p=Path(p);rel=str(p.relative_to(ROOT))
    oid=subprocess.check_output(['git','rev-parse','origin/main:'+rel],text=True).strip()
    assert oid==subprocess.check_output(['git','hash-object',str(p)],text=True).strip(), ('UNPUSHED',rel)
    return oid
