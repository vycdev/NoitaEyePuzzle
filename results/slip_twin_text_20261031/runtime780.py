print('780_RUNTIME_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,pathlib,types,datetime,time,json,hashlib,collections,itertools,statistics,math,contextlib,subprocess,copy
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';P777=ROOT/'results/marathon41_20261031'
START=datetime.datetime(2026,10,31,18,21,50,tzinfo=datetime.timezone.utc)
for p in [G,G/'tmp',G/'cache']:p.mkdir(parents=True,exist_ok=True)
# All side effects are redirected before executing the unmodified imported code.
for n in ['core751.dylib','core759.dylib','odd764.dylib','laws769.dylib','walk770.dylib','physical_fast777.dylib','slow777.dylib']:
 p=G/n
 if not p.exists():p.symlink_to(P777/'generated'/n)
def load(name,path):
 m=types.ModuleType(name);m.__file__=str(D/path.name);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__);return m
sys.path.insert(0,str(D))
H=load('common777',P777/'common777.py')
from common777 import *
FA=load('fair777',P777/'fair777.py');LAW=load('laws777',P777/'laws777.py')
START=datetime.datetime(2026,10,31,18,21,50,tzinfo=datetime.timezone.utc)
for m in list(sys.modules.values()):
 if m and str(getattr(m,'__file__','')).startswith(str(ROOT/'results')):
  if hasattr(m,'G'):m.G=G
  if hasattr(m,'D'):m.D=D
  if hasattr(m,'START'):m.START=START
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='780000000',UV_THREADPOOL_SIZE='1')
SAVED=P777/'generated/main';BASE_MAP=list(B772.BASE_MAP);BASE83=list(S.BASE)
L32=[(i,j,t)for i,j,t in BASE83 if t-S.FORK[i,j]<=32];assert len(L32)==66
PRIMARY=['TWS_SB3L','TW_SB3L','K0_W1L','K0_F1L','R63_SB3L'];REFS=PRIMARY[2:];MACHINES=PRIMARY[:2];REPORT=['TW_BX','TWS_BX']
EVENTS=['CMm5','CMm','CM','CM5','CM5F','CMm5F','RUN5','FS5','NOBIN5F','MF','LATE4','LCM','LATE5','joint','NOBIN','NOBIN5']
LABELS=['FAILED_CONTROL','INCOMPLETE','NOT_BUILT','NO_TEXT','INSTRUMENT_WEAK','NULL_REACHES','UNPOWERED','CANDIDATE','PARTIAL','LATE_FIT','LATE_ONLY','NONE']
TARGET=dict(S2=66,E8=.227,R=363,J=111,M=12,largest=5,n5=18,passages=18,X=6,closures_m=7,histogram_distance=0,Omega=60/132,gaps_total64=564,b=110.904)
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);data=json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n'
 if base==D and len(data.encode())>850000:
  q=G/'tables'/n;q.parent.mkdir(exist_ok=True,parents=True);q.write_text(data)
  p.write_text(json.dumps(dict(task780_bulk_json=True,path=str(q.relative_to(ROOT)),sha256=sha(q),bytes=q.stat().st_size),sort_keys=True,indent=2)+'\n')
 else:p.write_text(data)
def read(p):
 x=json.loads(pathlib.Path(p).read_text())
 if isinstance(x,dict)and (x.get('task780_bulk_json')or x.get('task777_bulk_json')):
  q=ROOT/x['path'];assert sha(q)==x['sha256'];return json.loads(q.read_text())
 return x
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<(14400 if delivery else 12900);return v
def checkpoint(stage,**kw):save(stage.upper()+'_CHECKPOINT.json',dict(clock=clock(stage+'_checkpoint'),**kw))
def seal(s):save('CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
def state():assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(D/'CONTROL_LEDGER.json')
@contextlib.contextmanager
def text_context(kind,settle=3):
 old=S.MAP,S.BASE,S.PLANS,F.PLANS,F.BASE_EARLY
 S.MAP=BASE_MAP+(FA.added(settle)if kind in ['SB3L','BX']else[])
 S.BASE=BASE83 if kind in ['BX','W1','W2']else L32
 S.PLANS={};F.PLANS={};F.BASE_EARLY=F.equalities(S.closure(S.BASE))
 try:yield
 finally:S.MAP,S.BASE,S.PLANS,F.PLANS,F.BASE_EARLY=old
PLANS={}
def spec(a):
 a=a.removesuffix('_NULL')
 return 'SB3L'if a.endswith('SB3L')else'BX'if a.endswith('BX')else'F1L'if a=='K0_F1L'else'W1L'if a=='K0_W1L'else a.split('_')[-1]
def plan780(kind,settle=3):
 key=kind,settle
 if key in PLANS:return PLANS[key]
 with text_context(kind,settle):
  if kind=='SB3L':
   anchors=[x for x in L32 if x[2]-S.FORK[x[:2]]>=4]
   wanted=sorted({(i,j,u)for i,j,t in anchors for u in range(max(S.FORK[i,j]+1,t-3),t+1)})
   order=anchors+[x for x in wanted if x not in anchors];selected=[];loss=[]
   for h in order:
    why=S.feasible(S.closure(selected+[h]))
    if why:loss.append(dict(site=h,reason=why))
    else:selected.append(h)
   p=F.finish(3,wanted,selected,loss,[])
  elif kind=='F1L':p=F.plan(1,'F4')
  else:p=S.plan(2 if kind in ['BX','W2']else 1)
  p=copy.deepcopy(p)
 PLANS[key]=p;return p
def no24(pt):
 for i,j,f in S.TREE:
  run=0
  for t in range(f+1,min(L[i],L[j])):
   run=run+1 if pt[i][t]==pt[j][t]else 0
   if run>=24:return dict(i=i,j=j,start=t-23,end=t+1)
 return None
def independent_source(s,allow24=False):
 p=plan780(s['text_kind'],s['settling']);flat=sum(s['pt'],[])
 # Direct edge checks are separate from union-find and native Gibbs sampling.
 for a,b in BASE_MAP+(FA.added(s['settling'])if s['text_kind']in ['SB3L','BX']else[]):assert flat[a]==flat[b]
 for i,j,t in p['sites']:assert s['pt'][i][t]==s['pt'][j][t]
 for i,j,f in S.TREE:assert s['pt'][i][:f]==s['pt'][j][:f]and s['pt'][i][f]!=s['pt'][j][f]
 if not allow24:assert no24(s['pt'])is None
 assert s['source_hash']==digest(s['pt'])and s['plan_hash']==digest(p)
 return True
def source780(t,i,kind,settle=3):
 p=plan780(kind,settle);b=S.book_for(i);m=S.model(b);A=m['A'];ids=np.array(p['ids'],np.int32);neq=np.array(p['neq'],np.int32);cl=np.array(p['clauses'],np.int32);vals=np.empty(len(p['groups']),np.int32)
 seed=int.from_bytes(hashlib.sha256(canon([780000000,'source',t,kind,settle]).encode()).digest()[:8],'little')
 offs=np.array(OFF,np.int32);lens=np.array(L,np.int32)
 code=S.native_source().sample759(A,len(vals),ids.ctypes.data,offs.ctypes.data,lens.ctypes.data,neq.ctypes.data,len(neq),cl.ctypes.data,len(cl),m['logp'].ctypes.data,seed,vals.ctypes.data)
 assert code==0,dict(code=code,trial=t,kind=kind)
 flat=vals[ids].tolist();pt=[flat[o:o+n]for o,n in zip(OFF,L)]
 s=dict(trial=t,index=i,w=3 if kind=='SB3L'else 2 if kind in ['BX','W2']else 1,book=b['book'],language=b['language'],A=A,pt=pt,source_hash=digest(pt),seed=seed,text_kind=kind,settling=settle if kind in ['SB3L','BX']else 0,mode='F4'if kind=='F1L'else'unfenced',plan_hash=digest(p))
 # Reference plans are independent of settle; canonicalize their stored hash.
 if kind not in ['SB3L','BX']:s['plan_hash']=digest(plan780(kind,0))
 independent_source(s,True);return s
def slip_list(q):
 v=[];x=0
 while x<=39:
  v.append(x);x+=3 if len(v)%q==0 else 2
 return v
def slip_geometry():
 # Only geometry and largest alphabet enter this deterministic choice.
 A=max(len(b['alphabet'])for b in S.books());out=[]
 for q in range(1,42):
  xx=slip_list(q);bank=[v+o for v in xx for o in [0,41]][:A];counts=[0,0]
  for o in [0,41]:
   v=[x-o for x in bank if o<=x<o+41]
   for x,y in itertools.combinations(v,2):
    if 2<=y-x<=12:counts[(y-x)%2]+=1
  rate=counts[1]/sum(counts)if sum(counts)else 0
  out.append(dict(q=q,X_local=xx,bank=bank,even=counts[0],odd=counts[1],odd_share=rate,enough=2*len(xx)>=A))
 good=[x for x in out if x['enough']and x['odd_share']>=.40];assert good
 z=dict(good[-1]);z.update(A_max=A,candidates=out);return z
SLIP=slip_geometry();Q=SLIP['q']
def make_key780(a,base,t):
 if a.startswith('K0'):return base['K0']
 if a.startswith('R63')or a=='R_6_3_W2':return base['R_6_3']
 k=LAW.make_key('TWIN_ARC20',base['R_6_3'],t)
 if a.startswith('TWS'):
  xx=[slip_list(Q),[x+41 for x in slip_list(Q)]];X=sum(xx,[]);yy=[[x for x in range(o,o+41)if x not in X]for o in [0,41]]
  bank=[v for pair in itertools.zip_longest(*xx)for v in pair if v is not None];sx=sorted({x[i]for x in xx for i in range(4,11)});sy=sorted({y[i]for y in yy for i in range(4,10)}|{82})
  rng=np.random.Generator(np.random.PCG64(int(digest([777000000,'key','TWIN_ARC20',t,83,len(k['read'])])[:16],16)));actions=[];tapes=[]
  for letter in k['read']:
   P=list(range(83));pairs=[]
   for support in [sx,sy]:
    vv=rng.permutation(support).tolist()
    for j in range(3):x,y=vv[2*j:2*j+2];P[x],P[y]=P[y],P[x];pairs.append([x,y])
   actions.append([k['S'][P[p]]for p in range(83)]);tapes.append(pairs)
  k.update(read=bank[:len(k['read'])],actions=actions,tapes=tapes,geometry=dict(N=83,cycles=[41,41,1],X=X,bank=bank[:len(k['read'])],support_X=sx,support_Y=sy),slip_q=Q)
 return k
def key_geometry(k,a):
 if a.startswith(('TW','TWS')):
  LAW.audit_key(k)
  if a.startswith('TWS'):
   assert k['slip_q']==Q,'slip varies by alphabet'
   assert k['read']==[v+o for v in slip_list(Q)for o in [0,41]][:len(k['read'])],'slipped bank geometry'
 return True
def packet780(s,k,a,stage):
 q=W.packet(s,k,a,stage);q.update(text_kind=s['text_kind'],settling=s['settling'],mode=s['mode'],plan_hash=s['plan_hash']);return q
def null780(q):
 z=W.null_packet(q);z.update({k:q[k]for k in ['text_kind','settling','mode','plan_hash']});return z
def measure780(q):
 r=H.measure(q);r.update({k:q[k]for k in ['text_kind','settling','mode','plan_hash']});return extra780(r,q['S'])
def extra780(r,ct):
 r['CMm5F']=r['CMm5']and r['RUN5']
 r['LATE5']=bool(45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and r['bins'][2]<=24 and r['bins'][3]>=28 and r['bins'][4]<=24)
 gc=[sum(b[t]==b[t+g]for b in ct for t in range(len(b)-g))for g in range(2,65)];r['gaps64']=gc;r['gaps_total64']=sum(gc)
 def chi(v):
  h=collections.Counter(v);n=len(v);return(83*sum(x*x for x in h.values())-n*n)/n
 bodies=[s[o:]for s,o in zip(ct,R.OPEN)];r['b']=chi(sum(bodies,[]));r['B15']=abs(r['b']-110.904)<=15
 r['F_early']=chi(sum([b[:len(b)//2]for b in bodies],[]));r['F_late']=chi(sum([b[len(b)//2:]for b in bodies],[]));r['slope']=r['F_late']-r['F_early'];r['T_b']=abs(r['b']-110.904)
 masks={}
 for name,i,j in [('E1W1',0,1),('E4E5',6,8)]:
  f=S.FORK[i,j];actual=[g for g in range(1,65)if f+g<min(L[i],L[j])and ct[i][f+g]==ct[j][f+g]];wanted=[t-f for a,b,t in BASE83 if(a,b)==(i,j)and 1<=t-f<=64]
  masks[name]=dict(exact=actual==wanted,first_return=actual[0]if actual else None,first_return4=bool(actual)and actual[0]==4)
 r['fork_report_only']=masks
 return r
def keys780(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);job=folder/'jobs.json';out=folder/'keys.jsonl';job.write_text(canon(jobs))
 if not out.exists():
  cmd=[str(G/'watch780'),'keys_'+folder.parent.name,'240',str(D/'keyexec780.py'),str(job),str(out),str(folder/'pins.json')]
  p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();log=p.stdout.read();rc=p.wait();(folder/'launch.log').write_bytes(log);assert rc==0,log[-3000:]
 return {x['trial']:x for x in rows(out)}
def mid(v,t):return(sum(x<t for x in v)+.5*sum(x==t for x in v))/len(v)if v else None
def placement(v,t):
 p=mid(v,t);return 2*min(p,1-p)if p is not None else None
