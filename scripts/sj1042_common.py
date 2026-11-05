"""Task-local synthetic puzzle readability study; no historical imports."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/salad_judge_1042_20261105'
G = R/'generated'
for name in ['tmp', 'cache', 'books', 'models', 'packets']:
    (G/name).mkdir(parents=True, exist_ok=True)
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[name] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')
import datetime as dt, time, json, hashlib, re, math, random, collections
START = dt.datetime.fromisoformat('2026-11-05T00:51:48+00:00')
ABC = {27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p)
    return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) if p.is_file() else dict(path=str(p),missing=True)
def clock(stage, **kw):
    now=dt.datetime.now(dt.timezone.utc);sec=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=sec,
             charged_machine_minutes=sec/60,charge='all elapsed time; one numerical worker',**kw)
    with (R/'CLOCK1042.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert sec<12600,'3.5 hour awake limit'
    assert sec<12000,'200 conservative machine minutes including closeout'
    return row
def normalise(s,A):
    import unicodedata
    s=unicodedata.normalize('NFC',s).lower()
    return ' '.join(re.sub('[^'+ABC[A][:-1]+']+',' ',s).split())
def wilson(k,n):
    if not n:return [0.,1.]
    z=1.959963984540054;p=k/n;d=1+z*z/n
    c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [c-h,c+h]
