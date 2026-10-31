"""Step772: pinned scientific imports, task-owned BACK wrapper and execution state."""
import os,sys,pathlib,json,hashlib,time,datetime,collections,itertools,statistics,math,ctypes as C,subprocess,types,importlib.util,contextlib
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
sys.path[:0]=[str(D),str(ROOT/'results/clean_class_corner_20261031')]
import base766 as B
from base766 import R,S,W,F,ODD,np,canon,digest,rows,read,sha,L,OFF,FLOORS,interval,tail,event,describe,paired,paired_counts
START=datetime.datetime(2026,10,31,10,34,19,tzinfo=datetime.timezone.utc)
for mod in [B,R,S,W,F,ODD]:mod.G=G
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='772000000')
for name,target in [('core751.dylib',B.P766 if hasattr(B,'P766') else ROOT/'results/clean_class_corner_20261031'),('core759.dylib',ROOT/'results/clean_class_corner_20261031'),('odd764.dylib',ROOT/'results/clean_class_corner_20261031'),('laws769.dylib',ROOT/'results/marathon40_20261031')]:
 p=G/name
 if not p.exists():p.symlink_to(target/'generated'/name)
# Import the unedited769 law without executing its unrelated directory setup.
stub=types.ModuleType('base769')
for k,v in dict(B=B,W=W,C=C,R=R,S=S,ODD=ODD,G=G,np=np,digest=digest).items():setattr(stub,k,v)
sys.modules['base769']=stub
spec=importlib.util.spec_from_file_location('laws769',ROOT/'results/marathon40_20261031/laws769.py');LAW=importlib.util.module_from_spec(spec);spec.loader.exec_module(LAW)
BASE_MAP=list(S.MAP);BASE_PLANS=S.PLANS;CONTEXT_PLANS={}
PASSAGES=read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']
def merge_intervals(data):
 out=[]
 for (i,j,d),intervals in sorted(data.items()):
  merged=[]
  for s,e in sorted(intervals):
   if merged and s<=merged[-1][1]:merged[-1][1]=max(e,merged[-1][1])
   else:merged.append([s,e])
  out.extend((i,j,d,s,e)for s,e in merged)
 return out
def source_windows():
 z=collections.defaultdict(list)
 for p in PASSAGES:z[p['i'],p['j'],p['offset']].append((p['start'],p['end']))
 return merge_intervals(z)
WINDOWS=source_windows();SHORT=[v for v in WINDOWS if v[4]-v[3]==25]
def additions(d,short=False,forward=False,clip=False):
 out=[]
 for i,j,delta,s,e in SHORT if short else WINDOWS:
  for k in range(1,d+1):
   a,b=(e+k-1,e+delta+k-1)if forward else(s-k,s+delta-k)
   if not(0<=a<L[i]and 0<=b<L[j]):
    if clip:continue
    raise ValueError('BACK window clipped')
   out.append((OFF[i]+a,OFF[j]+b))
 return out
@contextlib.contextmanager
def map_context(d=0,short=False):
 oldmap,oldplans=S.MAP,S.PLANS
 S.MAP=BASE_MAP+additions(d,short);S.PLANS=CONTEXT_PLANS.setdefault((d,short),{})if d else BASE_PLANS
 try:yield
 finally:S.MAP,S.PLANS=oldmap,oldplans
PLAN_CACHE={}
def plan(w,d=0,short=False,mode='unfenced'):
 key=(w,d,short,mode)
 if key not in PLAN_CACHE:
  with map_context(d,short):PLAN_CACHE[key]=F.plan(w,'F4')if mode=='F4'else S.plan(w)
 return PLAN_CACHE[key]
SPECS={'R63_B3':('R_6_3',2,3,False,'unfenced'),'K0_B3':('K0',2,3,False,'unfenced'),'R63_W2':('R_6_3',2,0,False,'unfenced'),'K0_W1':('K0',1,0,False,'unfenced'),'K0_F1':('K0',1,0,False,'F4'),'R63_B3S':('R_6_3',2,3,True,'unfenced'),'R63_W1_B3':('R_6_3',1,3,False,'unfenced'),'TWIN41_B3':('TWIN41_R6C3',2,3,False,'unfenced'),'RECOIL2_B2':('RECOIL2',2,2,False,'unfenced')}
PRIMARY=['R63_B3','K0_W1','K0_F1','R63_B3_NULL','R63_W2','K0_B3'];REPORT=['R63_B3S','R63_W1_B3','TWIN41_B3','RECOIL2_B2']
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<14400-(0 if delivery else 1500);return v
def seal(s):save('CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
def state():assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(D/'CONTROL_LEDGER.json')
def source(t,i,arm):
 _,w,d,short,mode=SPECS[arm]
 with map_context(d,short):s=B.make_source(t,i,'F1'if mode=='F4'else'W'+str(w))
 s.update(back=d,back_short=short,source_tag=canon([w,d,short,mode]),plan_hash=digest(plan(w,d,short,mode)))
 return s
def separate_source(s):
 _,d,short,mode=json.loads(s['source_tag']);p=plan(s['w'],d,short,mode);flat=sum(s['pt'],[])
 # Direct literal checks, separate from union-find feasibility and native sampler.
 for a,b in BASE_MAP+additions(d,short):assert flat[a]==flat[b]
 for i,j,f in S.TREE:
  assert s['pt'][i][:f]==s['pt'][j][:f]and s['pt'][i][f]!=s['pt'][j][f]
  assert all(s['pt'][i][a:a+24]!=s['pt'][j][a:a+24]for a in range(f+1,min(L[i],L[j])-23))
 for i,j,t in p['sites']:
  assert s['pt'][i][t]==s['pt'][j][t]
  for a in range(max(S.FORK[i,j]+1,t-23),min(t,min(L[i],L[j])-24)+1):assert s['pt'][i][a:a+24]!=s['pt'][j][a:a+24]
 with map_context(d,short):S.hard_check(s['pt'],p)
 if mode=='F4':F.separate_check(s['pt'],p,mode)
 return True
def key(arm,kk,t):
 machine=SPECS[arm][0]
 if machine=='TWIN41_R6C3':return ODD.make_key(machine,kk['R_6_3'],t)
 if machine=='RECOIL2':return LAW.make_key(machine,kk['R_6_3'],t)
 return kk[machine]
def packet(s,k,arm,stage):
 q=W.packet(s,k,arm,stage)
 q.update({f:s[f]for f in ['mode','back','back_short','source_tag','plan_hash']});return q
def null_packet(q):
 z=W.null_packet(q);z.update({f:q[f]for f in ['mode','back','back_short','source_tag','plan_hash']});return z
def keys(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);out=folder/'keys.jsonl';job=folder/'jobs.json';job.write_text(canon(jobs))
 if not out.exists():
  tag='key_'+folder.parent.name+'_'+folder.name
  p=subprocess.Popen([str(G/'watch772'),tag,'0',str(D/'keyexec772.py'),str(job),str(out),str(folder/'pins.json')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();log=p.stdout.read().decode();rc=p.wait();(folder/'launch.log').write_text(log);assert rc==0,log
 kk={r['trial']:r for r in rows(out)};assert len(kk)==len(jobs);return kk
def native():R.native();S.native_source()
def checkpoint(n,**kw):save(n.upper()+'_CHECKPOINT.json',dict(clock=clock(n+'_checkpoint',delivery=n.startswith(('delivery','ledger'))),**kw))
