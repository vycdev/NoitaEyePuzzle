print('799_PYTHON_ENTRY',flush=True);import faulthandler;faulthandler.enable()
import os,sys,time,json,hashlib,datetime,signal,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),UV_THREADPOOL_SIZE='1')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
START=1793511702
CHILDREN=[];RECEIPTS=[]
def clock(stage):
 r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=time.time()-START,cpu=time.process_time())
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 assert r['awake_seconds']<10800
 print('799_CLOCK',stage,round(r['awake_seconds'],3),flush=True);return r

def save(path,obj):
 p=D/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(path):return json.loads((D/path).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def forward(sig,frame):
 for c in CHILDREN:
  if c.poll() is None:c.send_signal(sig)
 for c in CHILDREN:
  out,err=c.communicate()
  RECEIPTS.append(dict(interruption=sig,child_pid=c.pid,returncode=c.returncode,collected=True,stdout=out,stderr=err))
 save('generated/INTERRUPTION_COLLECTION.json',RECEIPTS)
 raise SystemExit(128+sig)
for s in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):signal.signal(s,forward)

def run(args,timeout=1200):
 signal.alarm(0);signal.setitimer(signal.ITIMER_PROF,0)
 c=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy());CHILDREN.append(c)
 try:out,err=c.communicate(timeout=timeout)
 except subprocess.TimeoutExpired:
  c.kill();out,err=c.communicate();RECEIPTS.append(dict(args=args,returncode=c.returncode,collected=True,timeout=True));raise RuntimeError('owned child timeout UNKNOWN')
 RECEIPTS.append(dict(args=args,returncode=c.returncode,collected=True,timeout=False));save('generated/CHILDREN_'+str(os.getpid())+'.json',RECEIPTS)
 if c.returncode:raise RuntimeError((c.returncode,out,err))
 return out,err
