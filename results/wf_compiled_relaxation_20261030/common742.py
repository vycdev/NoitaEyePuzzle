"""Task 742 utilities: serial work, repository-local storage, fixed clock."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,hashlib,datetime,time,subprocess,sys
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python';START=1793383275.0
START=datetime.datetime.fromisoformat('2026-10-30T18:01:15+00:00').timestamp()
CELLS=['WF11','BG00','RF11'];LENGTHS=[98,102,117,101,136,123,118,119,113]
def read(p):return json.loads(pathlib.Path(p).read_text())
def save(p,z):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(z,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def clock(stage):
 z={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':time.time()-START,'remaining':START+14400-time.time()}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if z['remaining']<1500:raise TimeoutError('delivery reserve')
 return z
def env():
 e=os.environ.copy();e.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONPYCACHEPREFIX=str(G/'cache'),EDIT_NAMESPACE='742000000');return e
def actions(q):return q.get('actions') or next(x['actions'] for x in read(G/'geometry.json') if x['id']==q['cell'])[:q.get('A',41)]
def call(q,tag,encoder,cap=60):
 f=G/'calls';f.mkdir(exist_ok=True);ip=f/(tag+'.input.json');op=f/(tag+'.'+encoder+'.json');save(ip,q);t=time.monotonic()
 try:
  r=subprocess.run([PY,'-B',str(D/(encoder+'742.py')),str(ip),str(op),str(max(.01,cap-1))],env=env(),capture_output=True,timeout=cap)
  if r.returncode:
   save(f/(tag+'.'+encoder+'.crash.json'),{'stderr':r.stderr.decode(),'returncode':r.returncode,'no_value':True});raise RuntimeError(r.stderr.decode())
  z=read(op)
 except subprocess.TimeoutExpired:z={'status':'UNKNOWN','reason':'inclusive compile+solve cap','assignment_returned':False};save(op,z)
 z['process_seconds']=time.monotonic()-t
 # Keep full native output in ignored storage; compact receipts retain event seal.
 if 'reducer' in z and 'events' in z['reducer']:
  rr=dict(z['reducer']);events=rr.pop('events');rr['event_count']=len(events);rr['events_sha256']=hashlib.sha256(json.dumps(events,sort_keys=True).encode()).hexdigest();z['reducer']=rr
 return z
# Load unchanged pinned implementations by their original import names; geometry is
# supplied explicitly to all pinned build/solve calls, so no old generated read occurs.
sys.path.insert(0,str(D/'pinned'))
from model736 import build,reduce_domains

def reduced(q,deadline):
 qq=dict(q,actions=actions(q));m=build(qq)
 r=reduce_domains(m,deadline)
 return m,r
