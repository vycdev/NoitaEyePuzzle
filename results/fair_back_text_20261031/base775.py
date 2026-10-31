"""Task-owned isolation around byte-pinned 772 scientific code."""
import os,sys,pathlib,types,datetime,time,json,hashlib,collections,contextlib
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
P772=ROOT/'results/delay_window_text_20261031'
sys.path.insert(0,str(D))
# Execute unedited source with a task-local __file__: all import-time links and
# runtime storage are redirected before the first side effect, not afterwards.
OLD=types.ModuleType('base772');OLD.__file__=str(D/'base772.py');sys.modules['base772']=OLD
exec(compile((P772/'base772.py').read_bytes(),str(P772/'base772.py'),'exec'),OLD.__dict__)
from base772 import *
START=datetime.datetime(2026,10,31,13,57,30,tzinfo=datetime.timezone.utc)
ORIGINAL_ADDITIONS=OLD.additions
SPARE=(7,8,-2,67,102)
assert SPARE in WINDOWS,(SPARE,WINDOWS)
def additions(d,short=False,forward=False,clip=False):
 out=[]
 for i,j,delta,s,e in SHORT if short else WINDOWS:
  if (i,j,delta,s,e)==SPARE:continue
  for k in range(1,d+1):
   a,b=(e+k-1,e+delta+k-1)if forward else(s-k,s+delta-k)
   if not(0<=a<L[i]and 0<=b<L[j]):
    if clip:continue
    raise ValueError('BACK window clipped')
   out.append((OFF[i]+a,OFF[j]+b))
 return out
OLD.additions=additions
SPECS={'R63_BX':('R_6_3',2,3,False,'unfenced'),'K0_BX':('K0',2,3,False,'unfenced'),'R63_W2':('R_6_3',2,0,False,'unfenced'),'K0_W1':('K0',1,0,False,'unfenced'),'K0_F1':('K0',1,0,False,'F4'),'R63_W1_BX':('R_6_3',1,3,False,'unfenced'),'TWIN41_BX':('TWIN41_R6C3',2,3,False,'unfenced')}
PRIMARY=['R63_BX','K0_W1','K0_F1','R63_BX_NULL','R63_W2','K0_BX'];REPORT=['R63_W1_BX','TWIN41_BX']
OLD.SPECS=SPECS
for mod in [B,R,S,W,F,ODD]:mod.G=G
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='775000000')
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with (D/'CLOCK.jsonl').open('a')as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<14400-(0 if delivery else 1500);return v
OLD.clock=clock;OLD.save=save
def checkpoint(n,**kw):save(n.upper()+'_CHECKPOINT.json',dict(clock=clock(n+'_checkpoint',delivery=n.startswith('delivery')),**kw))
def seal(s):save('CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
def state():assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(D/'CONTROL_LEDGER.json')
def source(t,i,arm):
 s=OLD.source(t,i,arm);s['back_variant']='BX'if s['back']else'unchanged';return s
def global_no24(pt):
 bad=[]
 for i,j,f in S.TREE:
  start=None
  for t in range(f+1,min(L[i],L[j])+1):
   same=t<min(L[i],L[j])and pt[i][t]==pt[j][t]
   if same and start is None:start=t
   if not same and start is not None:
    if t-start>=24:bad.append([i,j,start,t])
    start=None
 return bad
def separate_source(s):
 OLD.separate_source(s);assert not global_no24(s['pt']);return True
def packet(s,k,arm,stage):
 q=OLD.packet(s,k,arm,stage);q['back_variant']=s['back_variant'];return q
def null_packet(q):
 z=OLD.null_packet(q);z['back_variant']=q['back_variant'];return z
OLD.packet=packet if False else OLD.packet
def native():R.native();S.native_source()
