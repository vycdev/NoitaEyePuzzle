"""Step883 local receipts, time guard and read-only historical imports."""
import os,sys,pathlib,datetime,time,json,hashlib,random,math
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[n]='1'
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=datetime.datetime.fromisoformat('2026-11-02T05:57:03+00:00')
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def read(p):return json.loads(pathlib.Path(p).read_text())
def write(p,x):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def pin(p):
 p=pathlib.Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_s=(now-START).total_seconds(),**kw)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canonical(r)+'\n')
 print(canonical(r),flush=True);assert r['awake_s']<14400;return r
def checkpoint(stage,**kw):write(D/(stage.upper()+'_CHECKPOINT.json'),clock(stage,**kw))
def localenv():os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
localenv()
