import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,hashlib,datetime as dt,time,collections,math
if hasattr(os,'getpriority'):
 current=os.getpriority(os.PRIO_PROCESS,0)
 if current<10:os.nice(10-current)
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; ROOT=D.parents[1]
os.environ['TMPDIR']=str(G/'tmp');os.environ['XDG_CACHE_HOME']=str(G/'cache')
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030')
P=json.loads((D/'protocol670.json').read_text());H=tuple(P['H_ORDER']);ARMS=tuple(P['arms']);SCOPES=tuple(P['scopes']);SUBSETS=tuple(P['subsets'])
START=dt.datetime.fromisoformat(P['start_utc'])
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();q=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=P['cap_seconds']-used)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(json.dumps(q),flush=True)
 if used>=P['cap_seconds']-60:raise TimeoutError(stage)
 return used

def save(name,x,where=D):
 p=where/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):
 with pathlib.Path(p).open() as f:
  for line in f:
   if line.strip():yield json.loads(line)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def pin(p):return dict(path=str(p),bytes=pathlib.Path(p).stat().st_size,sha256=sha(p))
def ratio(a,b):return a/b if b else ('INF' if a else None)
def compare(a,b,fields=None):
 for k in (fields or a):
  x,y=a[k],b[k]
  if isinstance(x,(float,int)) and not isinstance(x,bool) and isinstance(y,(float,int)):
   assert math.isclose(x,y,abs_tol=2e-9,rel_tol=2e-10),(k,x,y)
  else:assert x==y,(k,x,y)
def bookid(r):return str(r['book']['id']) if isinstance(r['book'],dict) else str(r['book'])
def ident(r):return r['trial'],r['id']
def checkfreeze():
 for q in load(D/('CENSUS_FREEZE.json' if (D/'CENSUS_FREEZE.json').exists() else 'ANALYSIS_FREEZE.json'))['files']:assert sha(q['path'])==q['sha256'],q['path']
