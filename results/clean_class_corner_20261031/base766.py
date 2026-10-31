"""Pinned imports and repository-local runtime adapters; no imported code edits."""
import os,sys,pathlib,json,hashlib,time,datetime,collections,itertools,statistics,math,ctypes as C,types,importlib.util,subprocess
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
P759=ROOT/'results/map_corner_redteam_20261031';P762=ROOT/'results/first_bin_fence_20261031';P764=ROOT/'results/marathon39_20261031'
LANE2=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2');LANE3=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
SAVED759=LANE2/'results/map_corner_redteam_20261031/generated/main';SAVED762=LANE2/'results/first_bin_fence_20261031/generated/main';SAVED752=ROOT/'results/map_corner_confirm_20261031/generated/main';SAVED751=LANE3/'results/flat_arm_redteam_20261030/generated/main';SAVED764=P764/'generated/pilot'
sys.path[:0]=[str(D),str(P759),str(P762)]
import run759 as R
canon=R.canon;digest=R.digest;rows=R.rows
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text())
# Supply the legacy third-receipt request from a SYNTHETIC saved source.
_saved=next(rows(SAVED759/'sources.jsonl'))
TREE=[(i,j,R.lcp(_saved['pt'][i],_saved['pt'][j]))for i,j in itertools.combinations(range(9),2)]
_original_read=R.read
def receipt_read(p):
 if pathlib.Path(p)==ROOT/'results/eye_map_source_20261030/INPUT.json':return {'fork_pairs':TREE}
 return _original_read(p)
R.read=receipt_read
import source759 as S
import stages759 as W
import decision759 as V759
import validate759 as Q759
import fence762 as F
import numpy as np
from scipy.stats import beta,binom
from functools import lru_cache
R.G=G;S.G=G;W.G=G
_stub=types.ModuleType('common764')
for _k,_v in dict(np=np,C=C,R=R,W=W,G=G,digest=digest).items():setattr(_stub,_k,_v)
sys.modules['common764']=_stub
_spec=importlib.util.spec_from_file_location('laws764',P764/'laws764.py');ODD=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(ODD)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='766000000',UV_THREADPOOL_SIZE='1')
L=R.L;OFF=R.OFF;FLOORS=R.FLOORS
START=datetime.datetime(2026,10,31,7,18,42,tzinfo=datetime.timezone.utc)
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),worker_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<14400-(0 if delivery else 1500);return v

def native():R.native();S.native_source()
def seal(s):save('CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
def state():
 assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(D/'CONTROL_LEDGER.json')
@lru_cache(None)
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.]
@lru_cache(None)
def tail(w,l):return float(binom.sf(w-1,w+l,.5))if w+l else 1.
def event(v):return dict(count=int(sum(v)),n=len(v),exact95=interval(int(sum(v)),len(v)))
describe=V759.describe
def paired_counts(c):
 a,b=c[2],c[1];return dict(n=sum(c),cells_00_01_10_11=list(map(int,c)),n10=int(a),n01=int(b),p_R=tail(int(a),int(b)),p_K=tail(int(b),int(a)),discordant_share_exact95=interval(int(a),int(a+b))if a+b else[0.,1.])
def paired(a,b):
 assert len(a)==len(b);c=[0]*4
 for x,y in zip(a,b):c[2*bool(x)+bool(y)]+=1
 return paired_counts(c)
PRIMARY=['R_6_3_W2','K0_W2','K0_W1','K0_F1']
SPECS={a:(('R_6_3'if a.startswith('R_6_3')else'TWIN41_R6C3'if a.startswith('TWIN41')else'K0_LOW'if a.startswith('K0_LOW')else'K0'),1 if a.endswith(('W1','F1'))else 2,'F4'if a.endswith('F1')else'unfenced')for a in PRIMARY+['R_6_3_W1','R_6_3_F1','K0_LOW_W1','K0_LOW_F1','TWIN41_W2']}
def make_source(t,i,dial):return F.generate(t,i,1,'F4')if dial=='F1'else dict(S.generate(t,i,int(dial[1:])),mode='unfenced')
def packet(s,k,a,stage):
 q=W.packet(s,k,a,stage);q.update(mode=s['mode'],plan_hash=plan_hash(s['w'],s['mode']));return q
def null_packet(q):
 z=W.null_packet(q);z.update(mode=q['mode'],plan_hash=q['plan_hash']);return z
def measured(q):
 r=W.measured(q);r.update(mode=q['mode'],plan_hash=q['plan_hash']);return r

def child(cmd,tag):
 import select
 lp=C.CDLL('/usr/lib/libproc.dylib');lp.proc_pid_rusage.argtypes=[C.c_int,C.c_int,C.c_void_p]
 for attempt in range(3):
  p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();start=time.monotonic();checked=False;stalled=False
  with(G/(tag+'.log')).open('ab')as log:
   while p.poll()is None:
    ready,_,_=select.select([p.stdout],[],[],2)
    if ready:log.write(os.read(p.stdout.fileno(),8192));log.flush()
    if not checked and time.monotonic()-start>=90:
     checked=True;buf=C.create_string_buffer(4096);rc=lp.proc_pid_rusage(p.pid,0,buf);cpu=None if rc else(C.c_uint64.from_buffer(buf,16).value+C.c_uint64.from_buffer(buf,24).value)/1e9
     if cpu is not None and cpu<1:
      p.terminate();p.wait();stalled=True
      with(D/'WATCHDOG.jsonl').open('a')as f:f.write(canon(dict(event='STARTUP_STALL',tag=tag,attempt=attempt,cpu=cpu,wall=time.monotonic()-start))+'\n')
      break
   log.write(p.stdout.read());log.flush()
  if not stalled:assert p.wait()==0,(tag,(G/(tag+'.log')).read_text()[-3000:]);return
 raise RuntimeError('STARTUP_STALL exhausted '+tag)
def keys(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);out=folder/'keys.jsonl';job=folder/'jobs.json';job.write_text(canon(jobs));assert not out.exists()
 child(['node',str(D/'keys766.cjs'),str(job),str(out),str(folder/'pins.json')],'keys_'+folder.name)
 return {r['trial']:r for r in rows(out)}

@lru_cache(None)
def plan_hash(w,mode):return digest(F.plan(w,mode))
