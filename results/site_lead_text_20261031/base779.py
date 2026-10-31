print('779_BASE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,types,datetime,time,json,hashlib,collections,contextlib,copy
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
START=datetime.datetime.fromisoformat('2026-10-31T17:39:44+00:00')
P775=ROOT/'results/fair_back_text_20261031';P772=ROOT/'results/delay_window_text_20261031'
LANE1=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
for n,p in [('core751.dylib','clean_class_corner_20261031'),('core759.dylib','clean_class_corner_20261031'),('odd764.dylib','clean_class_corner_20261031'),('laws769.dylib','marathon40_20261031')]:
 q=G/n
 if not q.is_symlink() and not q.exists():q.symlink_to(LANE1/'results'/p/'generated'/n)
sys.path[:0]=[str(D),str(P775),str(P772)]
OLD775=types.ModuleType('base775');OLD775.__file__=str(D/'base775.py');sys.modules['base775']=OLD775
exec(compile((P775/'base775.py').read_bytes(),str(P775/'base775.py'),'exec'),OLD775.__dict__)
from base775 import *
START=datetime.datetime.fromisoformat('2026-10-31T17:39:44+00:00')
for mod in [OLD775,OLD,B,R,S,W,F,ODD]:mod.G=G
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='779000000',PYTHONDONTWRITEBYTECODE='1')
def beat():
 if os.getenv('CPU779_PATH'):pathlib.Path(os.environ['CPU779_PATH']).write_text(str(time.process_time()))
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**kw):
 beat();now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<14400-(0 if delivery else 1500);return v
def checkpoint(n,**kw):save(n.upper()+'_CHECKPOINT.json',dict(clock=clock(n+'_checkpoint',delivery=n.startswith(('delivery','validation'))),**kw))
for mod in [OLD775,OLD,B,R,S,W,F,ODD]:
 mod.START=START
 if hasattr(mod,'clock'):mod.clock=clock
 if hasattr(mod,'checkpoint'):mod.checkpoint=checkpoint
 if hasattr(mod,'save'):mod.save=save
def seal(s,folder=D):
 save('CONTROL_LEDGER.json',s,folder);(folder/'CONTROL_LEDGER.sha256').write_text(sha(folder/'CONTROL_LEDGER.json')+'\n')
def state(folder=D):
 assert sha(folder/'CONTROL_LEDGER.json')==(folder/'CONTROL_LEDGER.sha256').read_text().strip();return read(folder/'CONTROL_LEDGER.json')
ALL_SITES=list(S.BASE);L32=[h for h in ALL_SITES if h[2]-S.FORK[h[:2]]<=32];FAR=[h for h in ALL_SITES if h not in L32]
assert len(L32)==66 and len(FAR)==17
# machine, BACK3X, sites, width, frozen fence
SPECS={'R63_SB3L':('R_6_3',True,'SB3L',0,'unfenced'),'K0_W1L':('K0',False,'L32',1,'unfenced'),'K0_F1L':('K0',False,'L32',1,'F4'),'R63_BXL2':('R_6_3',True,'L32',2,'unfenced'),'R63_BXL1':('R_6_3',True,'L32',1,'unfenced'),'K0_SB3L':('K0',True,'SB3L',0,'unfenced'),'R63_BX':('R_6_3',True,'ALL',2,'unfenced'),'K0_W1':('K0',False,'ALL',1,'unfenced'),'R63_W2':('R_6_3',False,'ALL',2,'unfenced'),'K0_F1':('K0',False,'ALL',1,'F4')}
PRIMARY=['R63_SB3L','K0_W1L','K0_F1L','R63_SB3L_NULL']
REPORT=['R63_BXL2','R63_BXL1','K0_SB3L','R63_BX','K0_W1']
def text_tag(arm):return canon(list(SPECS[arm][1:]))
@contextlib.contextmanager
def text_context(back,scope):
 oldmap,oldbase,oldplans,fp,early=S.MAP,S.BASE,S.PLANS,F.PLANS,F.BASE_EARLY
 S.MAP=BASE_MAP+(additions(3)if back else[]);S.BASE=L32 if scope in ['L32','SB3L']else ALL_SITES;S.PLANS={};F.PLANS={};F.BASE_EARLY=F.equalities(S.closure(S.BASE))
 try:yield
 finally:S.MAP,S.BASE,S.PLANS,F.PLANS,F.BASE_EARLY=oldmap,oldbase,oldplans,fp,early
PLANS779={}
def plan779(arm):
 tag=text_tag(arm)
 if tag in PLANS779:return PLANS779[tag]
 _,back,scope,w,mode=SPECS[arm]
 with text_context(back,scope):
  if scope=='SB3L':
   anchors=[h for h in L32 if h[2]-S.FORK[h[:2]]>=4]
   wanted=sorted({(i,j,x)for i,j,t in anchors for x in range(max(S.FORK[i,j]+1,t-3),t+1)})
   order=anchors+[x for x in wanted if x not in anchors];selected=[];loss=[]
   for h in order:
    why=S.feasible(S.closure(selected+[h]))
    if why:loss.append(dict(site=h,reason=why))
    else:selected.append(h)
   p=F.finish(w,wanted,selected,loss,[])
  else:p=F.plan(w,mode)if mode=='F4'else S.plan(w)
 p=copy.deepcopy(p);p.update(text_tag=tag,back3x=back,site_scope=scope,mode=mode);PLANS779[tag]=p;return p
def source779(t,i,arm):
 _,back,scope,w,mode=SPECS[arm];b=S.book_for(i);m=S.model(b);A=m['A'];p=plan779(arm)
 ids=np.array(p['ids'],np.int32);neq=np.array(p['neq'],np.int32);cl=np.array(p['clauses'],np.int32);vals=np.empty(len(p['groups']),np.int32)
 # Preserve the unedited 759/762 source law, keyed by fresh779 trial IDs.
 seedobj=[762000000,'source',t,w,mode]if mode=='F4'else[759000000,'source',t,w]
 seed=int.from_bytes(hashlib.sha256(canon(seedobj).encode()).digest()[:8],'little');offs=np.array(OFF,np.int32);lens=np.array(L,np.int32)
 code=S.native_source().sample759(A,len(vals),ids.ctypes.data,offs.ctypes.data,lens.ctypes.data,neq.ctypes.data,len(neq),cl.ctypes.data,len(cl),m['logp'].ctypes.data,seed,vals.ctypes.data)
 if code!=0:raise ValueError('NO_VALUE source '+canon(dict(code=code,trial=t,arm=arm)))
 flat=vals[ids].tolist();pt=[flat[o:o+n]for o,n in zip(OFF,L)]
 s=dict(trial=t,index=i,w=w,mode=mode,book=b['book'],language=b['language'],A=A,pt=pt,source_hash=digest(pt),seed=seed,back=3 if back else 0,back_short=False,back_variant='BX'if back else'unchanged',text_tag=text_tag(arm),source_tag=text_tag(arm),site_scope=scope,plan_hash=digest(p))
 check_source(s,arm,global_check=False);return s
def separate_ids(arm):
 p=plan779(arm);_,back,scope,w,mode=SPECS[arm];adj=[set()for _ in range(1027)]
 edges=BASE_MAP+(additions(3)if back else[])+[(OFF[i]+t,OFF[j]+t)for i,j,f in S.TREE for t in range(f)]+[(OFF[i]+t,OFF[j]+t)for i,j,t in p['sites']]
 for a,b in edges:adj[a].add(b);adj[b].add(a)
 ids=[-1]*1027;groups=[]
 for a in range(1027):
  if ids[a]>=0:continue
  ids[a]=len(groups);todo=[a];group=[]
  while todo:
   x=todo.pop();group.append(x)
   for y in adj[x]:
    if ids[y]<0:ids[y]=ids[a];todo.append(y)
  groups.append(sorted(group))
 return ids,groups
def global24_separate(pt):return[(i,j,s)for i,j,f in S.TREE for s in range(f+1,min(L[i],L[j])-23)if pt[i][s:s+24]==pt[j][s:s+24]]
def check_source(s,arm,global_check=True):
 p=plan779(arm);flat=sum(s['pt'],[]);assert list(map(len,s['pt']))==L and digest(s['pt'])==s['source_hash']
 _,back,scope,w,mode=SPECS[arm]
 for a,b in BASE_MAP+(additions(3)if back else[]):assert flat[a]==flat[b]
 for i,j,f in S.TREE:assert s['pt'][i][:f]==s['pt'][j][:f]and s['pt'][i][f]!=s['pt'][j][f]
 for i,j,t in p['sites']:assert s['pt'][i][t]==s['pt'][j][t]
 for clause in p['clauses']:
  # Clauses store class IDs, so the direct counterpart is below.
  pass
 for i,j,t in p['sites']:
  for x in range(max(S.FORK[i,j]+1,t-23),min(t,min(L[i],L[j])-24)+1):assert s['pt'][i][x:x+24]!=s['pt'][j][x:x+24]
 if global_check:assert not global24_separate(s['pt'])
 return True
def packet779(s,k,arm,stage):
 q=W.packet(s,k,arm,stage)
 for f in ['mode','back','back_short','source_tag','plan_hash','back_variant','site_scope','text_tag']:q[f]=s[f]
 return q
def null779(q):
 z=W.null_packet(q)
 for f in ['mode','back','back_short','source_tag','plan_hash','back_variant','site_scope','text_tag']:z[f]=q[f]
 return z
def native():R.native();S.native_source()
def key779(arm,k):return k[SPECS[arm][0]]
