"""Owned step1072 puzzle audit paths; one serial numerical worker."""
import os, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/copy_premise_1072_20261105'
G = ROOT/'generated/cp1072'
for p in [R,G,G/'tmp',G/'cache',G/'inputs',G/'outputs']:
    p.mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, copy, ctypes as C, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time
START=dt.datetime.fromisoformat('2026-11-05T13:08:26+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113]
OFF=[sum(L[:i])for i in range(9)]
ABC='abcdefghijklmnopqrstuvwxyz '
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p);return dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);seconds=(now-START).total_seconds()
    x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=seconds,**kw)
    with(R/'CLOCK1072.jsonl').open('a')as f:f.write(canon(x)+'\n')
    print(canon(x),flush=True);assert seconds<12600,'3.5h limit';return seconds
def clone(lane):return ROOT.with_name('NoitaEyePuzzle'if lane==1 else f'NoitaEyePuzzle-lane{lane}')
def locate(rel,lanes=(3,1,2)):
    for lane in lanes:
        p=clone(lane)/rel
        if p.is_file():return p
    raise FileNotFoundError(rel)
def definitions(path,names,extra=None):
    ns=dict(globals());ns.update(extra or {})
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
    return ns
def checkpoint(message,paths=None):
    paths=paths or ['scripts/cp1072_common.py','scripts/cp1072_stage0.py',str(R.relative_to(ROOT))]
    subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','-c','pack.threads=1','commit','-m',message],cwd=ROOT,check=True)
    for _ in range(12):
        z=subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT)
        if z.returncode==0:return subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    raise RuntimeError('push retries exhausted')
def framing(ct):
    assert list(map(len,ct))==L
    assert all(ct[i][:n]==ct[j][:n]and ct[i][n]!=ct[j][n]for i,j,n in TREE)
def eye_packet():
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==RAW_SHA
    data=json.loads(raw)['messages'];ct=[data[n]['values'][1:]for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
    p=G/'inputs/EYE_INPUT.json';write(p,dict(ciphertext=ct));assert sha(p)==PACKET_SHA
    framing(ct);assert set(sum(ct,[]))==set(range(83))and all(x!=y for r in ct for x,y in zip(r,r[1:]))
    return ct
