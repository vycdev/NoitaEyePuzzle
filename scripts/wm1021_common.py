"""Task-owned whole-message puzzle experiments; no historical write imports."""
import sys
sys.dont_write_bytecode = True
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/whole_message_1021_20261104'
G = R / 'generated'
for d in ['tmp','cache','inputs','outputs','answers','books','models','tables']:
    (G/d).mkdir(parents=True, exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),
                  PYTHONDONTWRITEBYTECODE='1')
import json, hashlib, datetime, time, subprocess, random, itertools, math, re, collections, functools, unicodedata
START = datetime.datetime.fromisoformat('2026-11-04T17:41:36+00:00')
LANE1 = Path('/Users/vycdev/code/NoitaEyePuzzle')
LANE3 = Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
L = [98,102,117,101,136,123,118,119,113]
OPEN = [24,24,24,5,9,5,20,20,20]
SHAPE = [30,30,30,6,11,6,25,25,25]
ABC = {27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
OFF = [sum(L[:i]) for i in range(9)]
TREE = [(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else
         9 if i in (4,6,7,8) and j in (4,6,7,8) else 5)
        for i,j in itertools.combinations(range(9),2)]
GROUPS = [([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),
          ([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
# Published positions only, never ciphertext or a historical answer. The
# older969 synthetic34-grid above is not the public eighteen-passage geometry.
PAIRS = [tuple(r) for r in json.loads((ROOT/'results/marathon75_1018_20261104/STRUCTURE1018.json').read_text())['pairs']]
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def append(p,x):
    with Path(p).open('a') as f:f.write(canon(x)+'\n')
def clock(stage, **kw):
    now=datetime.datetime.now(datetime.timezone.utc)
    sec=(now-START).total_seconds()
    overlap=sum(read(G/'overlap.json')) if (G/'overlap.json').exists() else 0
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=sec,
             conservative_machine_seconds=sec+overlap,**kw)
    append(R/'CLOCK1021.jsonl',row)
    assert sec<14400,'FOUR_HOUR_AWAKE_LIMIT'
    assert sec+overlap<13200,'220_MACHINE_MINUTE_LIMIT'
    print(canon(row),flush=True);return row
def guard(cap=0, deadline=12000):
    row=clock('budget_check',next_cap=cap)
    assert row['awake_seconds']+cap<deadline
    assert row['conservative_machine_seconds']+cap<12000,'20-minute closeout reserve'
def module(path,name):
    import types
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(Path(path).read_text(),str(path),'exec'),m.__dict__)
    return m
def flatten(x):return sum(x,[])
def pattern(row):
    seen={};return [seen.setdefault(a,len(seen)) for a in row]
def validate_framing(rows):
    assert list(map(len,rows))==L
    for i,j,n in TREE:assert rows[i][:n]==rows[j][:n]and rows[i][n]!=rows[j][n],(i,j,n)
