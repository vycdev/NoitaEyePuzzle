print('782_BASE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,os,pathlib,types,datetime,time,copy,json,hashlib,collections,itertools
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';P779=ROOT/'results/site_lead_text_20261031'
sys.path.insert(0,str(P779))
OLD779=types.ModuleType('base779');OLD779.__file__=str(D/'base779.py');sys.modules['base779']=OLD779
exec(compile((P779/'base779.py').read_bytes(),str(P779/'base779.py'),'exec'),OLD779.__dict__)
from base779 import *
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
START=datetime.datetime.fromisoformat('2026-10-31T20:06:28+00:00')
def beat():
 if os.getenv('CPU782_PATH'):pathlib.Path(os.environ['CPU782_PATH']).write_text(str(time.process_time()))
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**kw):
 beat();now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<14400-(0 if delivery else 1500);return v
def checkpoint(n,**kw):save(n.upper()+'_CHECKPOINT.json',dict(clock=clock(n+'_checkpoint',delivery=n.startswith(('validation','delivery'))),**kw))
def seal(s,folder=D):
 save('CONTROL_LEDGER.json',s,folder);(folder/'CONTROL_LEDGER.sha256').write_text(sha(folder/'CONTROL_LEDGER.json')+'\n')
def state(folder=D):
 assert sha(folder/'CONTROL_LEDGER.json')==(folder/'CONTROL_LEDGER.sha256').read_text().strip();s=read(folder/'CONTROL_LEDGER.json')
 if folder==D:assert s['repairs']==read(D/'REPAIRS.json')
 return s
REF_SPECS=copy.deepcopy(OLD779.SPECS)
SPECS={'R63_SB3L':('R_6_3',True,'SB3L',0,'unfenced'),'IRREG_SB3L':('IRREG_R6_3',True,'SB3L',0,'unfenced'),'K0_F2L':('K0',False,'L32',2,'F4'),'K0_F3L':('K0',False,'L32',3,'F4'),'K0_FSL':('K0',False,'SB3L',0,'F4'),'K0_F1L':REF_SPECS['K0_F1L'],'K0_LOW_F2L':('K0_LOW',False,'L32',2,'F4'),'K0_W1':REF_SPECS['K0_W1'],'R63_W2':REF_SPECS['R63_W2']}
PRIMARY=['R63_SB3L','IRREG_SB3L','K0_F2L','K0_F3L','K0_FSL'];DIALS=PRIMARY[2:];NULLS=[a+'_NULL'for a in PRIMARY[1:]];REPORT=['K0_F1L','K0_LOW_F2L']
_original_plan=OLD779.plan779
PLANS={}
def plan782(arm):
 tag=text_tag(arm)
 if tag in PLANS:return PLANS[tag]
 machine,back,scope,w,mode=SPECS[arm]
 if scope=='SB3L'and mode=='F4':
  with text_context(back,scope):
   anchors=[h for h in L32 if h[2]-S.FORK[h[:2]]>=4]
   wanted=sorted({(i,j,x)for i,j,t in anchors for x in range(max(S.FORK[i,j]+1,t-3),t+1)})
   order=anchors+[x for x in wanted if x not in anchors];selected=[];loss=[];fenced=[]
   for h in order:
    u=S.closure(selected+[h]);why=S.feasible(u)
    if why:loss.append(dict(site=h,reason=why));continue
    if h not in anchors and F.equalities(u)-F.BASE_EARLY:fenced.append(h);continue
    selected.append(h)
   p=F.finish(w,wanted,selected,loss,fenced)
  p.update(text_tag=tag,back3x=back,site_scope=scope,mode=mode)
 else:p=_original_plan(arm)
 PLANS[tag]=p;return p
for k,v in dict(SPECS=SPECS,PRIMARY=PRIMARY,REPORT=REPORT,plan779=plan782).items():setattr(OLD779,k,v)
for mod in [OLD779,OLD775,OLD,B,R,S,W,F,ODD]:
 mod.G=G;mod.START=START
 if hasattr(mod,'clock'):mod.clock=clock
 if hasattr(mod,'checkpoint'):mod.checkpoint=checkpoint
 if hasattr(mod,'save'):mod.save=save
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='782000000')
source782=OLD779.source779;packet782=OLD779.packet779;null782=OLD779.null779;check_source=OLD779.check_source
plan779=plan782
import reduce779 as V779
# Import the pinned 740 counter with no cohort or clock side effects.
spec=__import__('importlib.util',fromlist=['']).spec_from_file_location('gap740',ROOT/'results/sparse_reader_dose_20261030/common740.py');GAP=__import__('importlib.util',fromlist=['']).module_from_spec(spec);spec.loader.exec_module(GAP)
GAP.G=G;GAP.P=D;GAP.START=START;GAP.clock=clock
EYE_GAPS=read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled'];EYE_RAW=[EYE_GAPS[str(g)]for g in range(2,13)];EYE_OV=GAP.ov(EYE_RAW)
assert EYE_OV=={'O':60,'V':72,'total':132,'Omega':60/132}
def omega(ct):return dict(raw_short=GAP.positions(ct,range(2,13)),**GAP.ov(GAP.positions(ct,range(2,13))))
def omega_summary(v):
 z=dict(Omega=describe([r['Omega']for r in v if r['Omega']is not None]),total=describe([r['total']for r in v]),placement=GAP.band([(r['O'],r['V'])for r in v]),total_placement=GAP.two_scalar([r['total']for r in v],132))
 z['b']=z['placement']['two_sided'];z['Omega_relative15']=event([r['Omega'] is not None and .85*(60/132)<=r['Omega']<=1.15*(60/132) for r in v]);z['B15']=None;z['b_Eye_placement']=None;z['flat_b_status']='LATE_DESCRIPTIVE_UNAVAILABLE: allowed four Eye receipts have no masked b target; synthetic b is separate FLAT_B_TABLES.json';z['total_B15']=event([.85*132<=r['total']<=1.15*132 for r in v]);return z
