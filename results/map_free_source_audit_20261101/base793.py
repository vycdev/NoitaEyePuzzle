print('793_BASE_ENTRY', flush=True); import faulthandler; faulthandler.enable()
import os, sys, json, hashlib, pathlib, datetime, time, collections, itertools, math
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]; G=D/'generated'
START=datetime.datetime.fromisoformat('2026-11-01T03:32:14+00:00')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='781000000',NOITA_DATA_ROOT=str(ROOT/'results/sticky_class_dose_20261030/generated/public'))
L=[98,102,117,101,136,123,118,119,113]
OPEN=[24,24,24,5,9,5,20,20,20]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
HIST=ROOT/'results/marathon42_20261031'
BULK=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon42_20261031/generated')
VENDOR=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon37_20261030/generated/closure/vendor')
SELECTED=['CIRCULATION_URN','RECORD_LEMMA_FIELDS']
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for chunk in iter(lambda:f.read(1<<20),b''): h.update(chunk)
 return h.hexdigest()
def read(p): return json.loads(pathlib.Path(p).read_text())
def save(n,x,folder=D):
 p=folder/n; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(canon(x)+'\n')
def rows(p):
 with pathlib.Path(p).open() as f:
  for line in f:
   if line.strip(): yield json.loads(line)
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds()
 r=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,own_cpu_seconds=time.process_time(),**kw)
 with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(canon(r)+'\n')
 print(canon(r),flush=True)
 if os.environ.get('STEP793_REPLAY')!='1': assert elapsed < 10800-(0 if delivery else 1500)
 return r
def event(c,s):
 dr,dj=(20,5) if s==0 else (22,7)
 terms=dict(M12=c['M']>=12,largest5=c['largest']<=5,R_band=327<=c['R']+dr<=399,J_band=100<=c['J']+dj<=122)
 return dict(A=all(terms.values()),**terms)
def opening(pt):
 return [next((t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b),min(len(pt[i]),len(pt[j]))) for i,j in itertools.combinations(range(len(pt)),2)]
