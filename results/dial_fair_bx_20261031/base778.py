"""Task-local execution of pinned wrappers, with no historical path mutations."""
import os,sys,pathlib,types,datetime,time,json,hashlib,collections
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
sys.path.insert(0,str(D))
P775=ROOT/'results/fair_back_text_20261031'
OLD775=types.ModuleType('base775');OLD775.__file__=str(D/'base775.py');sys.modules['base775']=OLD775
exec(compile((P775/'base775.py').read_bytes(),str(P775/'base775.py'),'exec'),OLD775.__dict__)
from base775 import *
START=datetime.datetime(2026,10,31,16,35,56,tzinfo=datetime.timezone.utc)
PRIMARY=['R63_W1_BX','K0_W1','K0_F1','R63_W1_BX_NULL']
REPORT=['R63_BX','R63_W2','R63_F1_BX']
SPECS={**OLD775.SPECS,'R63_F1_BX':('R_6_3',1,3,False,'F4')}
OLD775.SPECS=OLD.SPECS=SPECS
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<14400-(0 if delivery else 1500);return v
def checkpoint(stage,**kw):save(stage.upper()+'_CHECKPOINT.json',dict(clock=clock(stage,delivery=stage.startswith('delivery')),**kw))
def seal(s):save('CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
def state():assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(D/'CONTROL_LEDGER.json')
for mod in [OLD775,OLD,B,R,S,W,F,ODD]:
 mod.G=G;mod.START=START
 # Imported scientific functions retain their defining modules; no clocks inherit772/775.
 if hasattr(mod,'clock'):mod.clock=clock
 if hasattr(mod,'checkpoint'):mod.checkpoint=checkpoint
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='778000000',UV_THREADPOOL_SIZE='1')
# Execute reducer modules in our namespace so no finalizer can write to775/772.
P772=ROOT/'results/delay_window_text_20261031'
spec=types.ModuleType('reduce775');spec.__file__=str(D/'reduce775.py');sys.modules['reduce775']=spec
sys.path.append(str(P772))
exec(compile((P775/'reduce775.py').read_bytes(),str(P775/'reduce775.py'),'exec'),spec.__dict__)
REF=spec
_base_plan778=OLD.plan
_fence_back_cache778={}
def plan(w,d=0,short=False,mode='unfenced'):
 if not d or mode!='F4':return _base_plan778(w,d,short,mode)
 previous=F.PLANS;F.PLANS=_fence_back_cache778.setdefault((d,short),{})
 try:return _base_plan778(w,d,short,mode)
 finally:F.PLANS=previous
OLD.plan=OLD775.plan=plan
def source(t,i,arm):
 if arm!='R63_F1_BX':return OLD775.source(t,i,arm)
 previous=F.PLANS;F.PLANS=_fence_back_cache778.setdefault((3,False),{})
 try:return OLD775.source(t,i,arm)
 finally:F.PLANS=previous
def packet(s,k,a,stage):return OLD775.packet(s,k,a,stage)
def null_packet(q):return OLD775.null_packet(q)
def key(a,kk,t):return OLD775.key(a,kk,t)
def native():R.native();S.native_source()
