"""Step 723 IO, fixed clock and single-thread environment. No research imports."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib,json,hashlib,time,datetime,math
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]; G=D/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-30T13:43:31+00:00')
CAP=14400; RESERVE=1500
ORDER=('DP24','K0','DP24_NULL','K0_NULL')
H_ORDER=('flatness','b','bc','T_b','T_bc','EW_raw','EW_b','EW_bc','C6','F_early','F_late','slope','E8','P8','first_event_H','rise')
FEATURES=('R','J','M','S2',*H_ORDER)
OPEN=(24,24,24,5,9,5,20,20,20)
def load(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):
    with pathlib.Path(p).open() as f:
        for s in f:
            if s.strip():yield json.loads(s)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'
def save(p,x):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(canonical(x))
def sha(p):
    h=hashlib.sha256()
    with pathlib.Path(p).open('rb') as f:
        for s in iter(lambda:f.read(1048576),b''):h.update(s)
    return h.hexdigest()
def pin(p):
    p=pathlib.Path(p);return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))
def clock(stage,delivery=False):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
    x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,remaining_seconds=CAP-elapsed)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canonical(x))
    print(canonical(x).strip(),flush=True)
    assert CAP-elapsed>(0 if delivery else RESERVE),('TIME_LIMIT',stage)
    return CAP-elapsed
def env():
    e=os.environ.copy();e.update(EDIT_NAMESPACE='723000000',NOITA_DATA_ROOT=str(G/'runtime'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PIP_CACHE_DIR=str(G/'cache'))
    return e
def num(x):return math.inf if x=='INF' else x
def ratio(a,b):return a/b if b else ('INF' if a else None)
