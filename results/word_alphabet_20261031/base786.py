print('786_BASE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,json,hashlib,datetime,time,collections,itertools,statistics,types,ctypes,copy,math
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';LANE1=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
START=datetime.datetime.fromisoformat('2026-10-31T22:57:06+00:00')
L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20];OFF=[0,98,200,317,418,554,677,795,914]
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='786000000',NOITA_DATA_ROOT=str(ROOT/'results/sticky_class_dose_20261030/generated/public'))
sys.path.insert(0,str(D))
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text())
def save(n,x,folder=D):
 p=folder/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def rows(p):
 with pathlib.Path(p).open() as f:
  for l in f:
   if l.strip():yield json.loads(l)
def beat():
 if os.getenv('CPU786_PATH'):pathlib.Path(os.environ['CPU786_PATH']).write_text(str(time.process_time()))
def clock(stage,delivery=False,**kw):
 beat();now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds();r=dict(stage=stage,utc=now.isoformat(),awake_seconds=e,own_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a') as f:f.write(canon(r)+'\n')
 print(canon(r),flush=True);assert e<14400-(0 if delivery else 1500),'delivery reserve';return r
 def_unused=0
 return r
def checkpoint(stage,**kw):save(stage.upper()+'_CHECKPOINT.json',dict(clock=clock(stage+'_after'),**kw))
def seal(s,folder=D):save('CONTROL_LEDGER.json',s,folder);(folder/'CONTROL_LEDGER.sha256').write_text(sha(folder/'CONTROL_LEDGER.json')+'\n')
def state(folder=D):assert sha(folder/'CONTROL_LEDGER.json')==(folder/'CONTROL_LEDGER.sha256').read_text().strip();return read(folder/'CONTROL_LEDGER.json')
def load_module(name,p,relocate=True):
 m=types.ModuleType(name);m.__file__=str(D/pathlib.Path(p).name) if relocate else str(p);sys.modules[name]=m;exec(compile(pathlib.Path(p).read_bytes(),str(p),'exec'),m.__dict__);return m
# Pinned pure functions; no historical main entry is invoked.
C781=load_module('common781',ROOT/'results/marathon42_20261031/common781.py');C781.D=D;C781.G=G;C781.START=START
merged=C781.merged;graph=C781.graph;slow_census=C781.slow_census;census=C781.census;ties=C781.ties
S781=load_module('saved781',ROOT/'results/marathon42_20261031/saved781.py');cycles=S781.cycles
M751=None
def module751():
 global M751
 if M751 is None:M751=load_module('audit751_786',ROOT/'results/flat_arm_redteam_20261030/audit751.py')
 return M751
C781.module751=module751
PRIMARY=['K41_WP','I41_WP','H82_WP','K41_WF','I41_WF','H82_WF']
BUILT=['K41_WP','I41_WP','K41_WF','I41_WF'];REFS=['K0_LP','I_LP','K0_LF','I_LF'];REPORT=['R41_WP','R41_WF','CODE_WP','CODE_WF']
REFERENCE={a:('I_L' if a.startswith('I') else 'K0_L')+a[-1] for a in PRIMARY}
EVENTS=['CMm5','CMm','CM','CM5F','RUN5','LATE5']
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='786000000')
