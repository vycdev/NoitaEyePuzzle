print('776_COMMON_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,json,hashlib,datetime,time,collections,itertools,math,statistics,subprocess,select,ctypes as C,copy
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';START=datetime.datetime.fromisoformat('2026-10-31T14:26:59+00:00');END=START.timestamp()+14400;STOP=END-1500
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='776000000',PYTHONDONTWRITEBYTECODE='1')
sys.path.insert(0,str(P))
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def load(p):return json.loads(pathlib.Path(p).read_text())
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def rows(p):
 with open(p)as f:
  for s in f:yield json.loads(s)
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);z=dict(stage=stage,utc=now.isoformat(),awake_seconds=now.timestamp()-START.timestamp(),remaining=END-now.timestamp(),own_cpu=time.process_time(),**kw)
 if os.getenv('CPU776_PATH'):pathlib.Path(os.environ['CPU776_PATH']).write_text(str(time.process_time()))
 with(P/'CLOCK.jsonl').open('a')as f:f.write(canon(z)+'\n')
 print(canon(z),flush=True);assert now.timestamp()<(END if delivery else STOP),'delivery reserve';return z
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20]
PRIMARY=['K0','K0_LOW','R_6_3'];REPORT=['TWIN41','R_6_2','R_6_4','R_6_1','LF4_TC6','QT_TC6_3','R_4_3','R_6_5','R_6_0','R_8_0']
def seal(x):save('CONTROL_LEDGER.json',x);(P/'CONTROL_LEDGER.sha256').write_text(sha(P/'CONTROL_LEDGER.json')+'\n')
def state():assert sha(P/'CONTROL_LEDGER.json')==(P/'CONTROL_LEDGER.sha256').read_text().strip();return load(P/'CONTROL_LEDGER.json')
def repair(kind,message,**kw):
 z=load(P/'REPAIRS.json');z[kind].append(dict(message=message,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw));save('REPAIRS.json',z)
def child(cmd,tag,env=None):
 # Called sequentially. CPU reports are written by the child itself, never by ps/libproc.
 for attempt in range(3):
  h=G/(tag+'.cpu');h.write_text('0');ee=os.environ.copy();ee.update(env or {});ee['CPU776_PATH']=str(h)
  p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=ee);p.stdin.close();start=time.monotonic();checked=False;stalled=False
  with(G/(tag+'.log')).open('ab')as f:
   while p.poll()is None:
    if select.select([p.stdout],[],[],1)[0]:f.write(os.read(p.stdout.fileno(),65536));f.flush()
    if not checked and time.monotonic()-start>=90:
     checked=True;cpu=float(h.read_text()or'0')
     if cpu<1:
      p.kill();p.wait();stalled=True
      with(P/'STARTUP_STALLS.jsonl').open('a')as w:w.write(canon(dict(event='STARTUP_STALL',tag=tag,attempt=attempt,cpu=cpu,wall=time.monotonic()-start))+'\n')
      break
   f.write(p.stdout.read())
  if not stalled:
   assert p.wait()==0,(tag,(G/(tag+'.log')).read_text()[-4000:]);return
 raise RuntimeError('STARTUP_STALL exhausted '+tag)
def compact(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(canon(x)+'\n')
