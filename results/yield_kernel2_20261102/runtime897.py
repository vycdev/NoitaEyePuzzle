"""Storage relocation of committed encoders/sources; no raw Eye loader."""
import os
from pathlib import Path
D=Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):
 os.environ[name]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import sys,json,time,datetime,hashlib,math,random,collections,itertools,ctypes as C,types,copy,subprocess,statistics
import numpy as np
from scipy.stats import binom,norm
START=datetime.datetime.fromisoformat('2026-11-02T11:00:31+00:00')
L=[98,102,117,101,136,123,118,119,113]; OFF=[sum(L[:i]) for i in range(9)]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i,j in itertools.combinations(range(9),2)]
OPEN=[max(f for i,j,f in TREE if b in (i,j))for b in range(9)]
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
MACHINES=['I_ARC','K_N1','W_N1','K0P','AK03_A22','AW03_A22']
PLANS=['REAL','SUM_F','BIN_F','RUN_F','PAIR_F','TA_C1_SCATTER_W32_q5','TA_C1_TEMPLATE_W32_q5','TA_G3L_SCATTER_W32_q5','TA_G3L_TEMPLATE_W32_q5','T1','T7','AS_C1_W16_q5']
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(*tags):return int(digest([897,*tags])[:16],16)
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 r=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(r)+'\n')
 write(G/'checkpoint.json',r);print(canon(r),flush=True)
 assert elapsed<14400,'four-hour limit'
 return r
PINS={}
def relocate(name,path,common=None):
 path=ROOT/path; PINS[str(path.relative_to(ROOT))]=sha(path)
 if common:
  for n in common[0]:sys.modules[n]=common[1]
 m=types.ModuleType(name);m.__file__=str(D/path.name);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__)
 return m
def compile_native(src,out):
 PINS[src]=sha(ROOT/src)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/src),'-o',str(G/out)],check=True)
def setup():
 checkpoint('stage1_build_before')
 for p in (G,G/'tmp',G/'cache'):p.mkdir(parents=True,exist_ok=True)
 for src,out in [('results/threaded_ancestry_20261102/native879.cpp','native879.dylib'),('results/k0_redteam_dose_20261102/encoder881.cpp','encoder881.dylib'),('results/alphabet_door_redteam_20261102/native886.cpp','native886.dylib'),('results/marathon52_20261102/source_native878.cpp','source878.dylib'),('results/marathon52_20261102/detect881.cpp','detect881.dylib'),('results/marathon52_20261102/cycles881.cpp','cycles881.dylib')]:compile_native(src,out)
 global BASE,K,IA,DK,DI,B,DOOR,FOLD,O,SB,F885,TA,AS878,TEXT891,BASE891
 BASE=relocate('common885','results/threaded_ancestry_20261102/common885.py')
 BASE.START=START;BASE.clock=checkpoint;BASE.checkpoint=checkpoint
 for n in ('common878','common879','common881'):sys.modules[n]=BASE
 K=relocate('laws879','results/threaded_ancestry_20261102/laws879.py')
 IA=relocate('codec878','results/threaded_ancestry_20261102/codec878.py')
 DK=relocate('decoder879','results/threaded_ancestry_20261102/decoder879.py')
 DI=relocate('decoder878','results/threaded_ancestry_20261102/decoder878.py')
 B=relocate('rebuild881','results/threaded_ancestry_20261102/rebuild881.py')
 doorbase=relocate('common886','results/alphabet_door_redteam_20261102/common886.py')
 DOOR=relocate('sampler886','results/alphabet_door_redteam_20261102/sampler886.py')
 FOLD=relocate('fold886','results/alphabet_door_redteam_20261102/rebuild886.py')
 O=relocate('observer881','results/threaded_ancestry_20261102/observer881.py')
 SB=relocate('sb878','results/threaded_ancestry_20261102/sb878.py')
 F885=relocate('law878','results/threaded_ancestry_20261102/law878.py')
 as885=relocate('ancestry878','results/threaded_ancestry_20261102/ancestry878.py')
 facade=types.ModuleType('runtime885');facade.__dict__.update(BASE.__dict__);facade.F=F885;facade.AS=as885
 sys.modules['runtime885']=facade
 TA=relocate('law885','results/threaded_ancestry_20261102/law885.py')
 # Own namespaces retain each source's historical seed convention.
 base878=relocate('source_common878','results/aligned_ancestry_20261102/common878.py')
 sys.modules['common878']=base878
 f878=relocate('law878','results/threaded_ancestry_20261102/law878.py')
 AS878=relocate('as_source878','results/threaded_ancestry_20261102/ancestry878.py')
 BASE891=relocate('common891','results/marathon52_20261102/common891.py')
 sys.modules['common878']=BASE891
 f891=relocate('law878','results/marathon52_20261102/law878.py')
 facade=types.ModuleType('runtime891');facade.__dict__.update(BASE891.__dict__);facade.F=f891
 sys.modules['runtime891']=facade
 TEXT891=relocate('source891','results/marathon52_20261102/source891.py')
 # All source plan reads below are explicit; SB.plan's raw loaders are never called.
 SB.plan=lambda: SB.PLAN if SB.PLAN is not None else (_ for _ in ()).throw(PermissionError('plan must be explicitly supplied'))
 write(D/'INPUT_PINS.json',PINS)
 checkpoint('stage1_build_complete',dependencies=len(PINS))
KEYBASE={}
def bases(n,trialbase,tag):
 jobs=[dict(trial=trialbase+i,A=27 if i%2==0 else 30)for i in range(n)]
 folder=G/tag;folder.mkdir(exist_ok=True);write(folder/'jobs.json',jobs)
 path=ROOT/'results/threaded_ancestry_20261102/keys879.cjs';PINS[str(path.relative_to(ROOT))]=sha(path)
 with(folder/'node.log').open('w')as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(path),str(folder/'jobs.json'),str(folder/'bases.jsonl')],stdout=log,stderr=subprocess.STDOUT,check=True)
 for line in(folder/'bases.jsonl').open():
  k=json.loads(line);KEYBASE[k['trial']]=k
 return jobs
ENC881=None
def key(trial,A,m):
 global ENC881
 if m=='I_ARC':
  k=dict(IA.make_key(trial,A),kind='IRREG',guard=False,window=3,form=0);k['spare']=next(p for p in range(83)if p not in k['read'])
 elif m in ('K_N1','W_N1'):
  k=K.configure(K.tape(KEYBASE[trial],1,'K'if m=='K_N1'else'W'),3,3)
 elif m=='K0P':
  if ENC881 is None:
   ENC881=C.CDLL(str(G/'encoder881.dylib'));ENC881.sample881.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_uint32,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p]
  k=B.frame(A,random.Random(BASE.seed('A-frame',trial,A,'FIXED')),False)
  wf,wn=B.supports(k['S'],k['read'],set(k['F']));aa=(C.c_int*(83*A))();tt=(C.c_int*(16*A))();at=(C.c_int*A)()
  status=ENC881.sample881(K.ints(k['S']),K.ints(k['read']),A,K.ints(wf),len(wf),K.ints(wn),len(wn),B.Stream(trial).s,0,0,aa,tt,at)
  assert status==0,('NOT_BUILT',m,status)
  k.update(actions=[list(aa[83*a:83*(a+1)])for a in range(A)],kind='K0',d=0,window=0,form=0,guard=True,spare=next(p for p in range(83)if p not in k['read']))
 else:
  assert A==22
  k=DOOR.build(A,'K'if m.startswith('AK')else'W',trial);DOOR.audit(k)
  k.update(d=0,window=3,form=0,guard=True)
 assert not k.get('not_built'),('NOT_BUILT',m,k)
 k['machine']=m
 return k
_prepared=None
def cipher(pt,k,audit=False):
 global _prepared
 if _prepared is None or _prepared[0]is not k:
  _prepared=(k,K.ints(k['deck']),K.ints(k['read']),K.ints(sum(k['actions'],[])),K.ints(k['S']))
 _,deck,bank,actions,frame=_prepared;z=[]
 for p in pt:
  outbuf=(C.c_int*len(p))();ng=C.c_int();ns=C.c_int()
  rc=K.LIB.encode879(K.ints(p),len(p),deck,bank,actions,frame,len(k['read']),k['d'],k['window'],k.get('form',0),int(k['guard']),k['spare'],k.get('table_seed',0),outbuf,C.byref(ng),C.byref(ns))
  assert rc==0,('encode',rc)
  z.append((list(outbuf),ng.value,ns.value))
 out=[x[0]for x in z]
 if audit:
  for p,c,e in zip(pt,out,z):assert DK.decode(c,k)==(p,e[1],e[2]),'independent decoder mismatch'
  if k['machine']=='I_ARC':
   for p,c in zip(pt,out):assert IA.encode(p,k,False)[0]==c,'I_ARC committed encoder mismatch'
  if k['machine'].startswith(('AK','AW')):assert DOOR.encrypt(k,pt)[0]==out,'door committed encoder mismatch'
  if k['machine']=='K0P':
   for p,c in zip(pt,out):assert B.encode(p,k)[0]==c,'881 committed encoder mismatch'
 assert all(x!=y for c in out for x,y in zip(c,c[1:]))
 return out
def source(plan,trial,index):
 if plan in ('REAL','SUM_F','BIN_F','RUN_F','PAIR_F'):
  sub='plans'if plan=='REAL'else'mainplans';pi=index%(128 if plan=='REAL'else 512)
  rel=Path('results/k0_redteam_dose_20261102/generated')/sub/f'{plan}_{pi}.json'
  path=ROOT/rel
  if not path.exists():path=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/rel
  SB.PLAN=read(path)
  for attempt in range(100):
   s=SB.generate(trial+1000000*attempt,index)
   if not s['reject_no24']:return s
  raise AssertionError('public source acceptance cap')
 if plan.startswith('TA_'):return TA.source(next(x for x in TA.SETTINGS if x['id']==plan),trial,index)
 if plan in ('T1','T7'):return TEXT891.source(plan,trial,index)
 spec=next(x for x in AS878.SETTINGS if x['id']==plan)
 for attempt in range(1000):
  s=AS878.generate(spec,trial+attempt,index)
  if not s['rejected']:AS878.validate(s);return s
 raise AssertionError('AS source acceptance cap')
def machine_text(s,m):return FOLD.fold(s['pt'],'fi')if m.endswith('A22')else s['pt']
def depth_census(pt,cap=5):
 z=np.zeros((5,6),dtype=np.int64)
 for a,b,f in TREE:
  d=0
  for lag in range(1,65):
   t=f+lag;d=d+1 if pt[a][t]==pt[b][t]else 0
   bi=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4
   z[bi,min(d,cap)]+=1
 return z
def ties(S,error=0):
 z=[0]*5
 for a,b,f in TREE:
  for lag in range(1,65):
   q=lag+error
   if 1<=q<=64 and S[a][f+lag]==S[b][f+lag]:z[0 if q<=4 else 1 if q<=8 else 2 if q<=16 else 3 if q<=32 else 4]+=1
 return z
def late(b):return bool(45<=sum(b[:4])<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24)
def wilson(k,n,z=1.96):
 if not n:return [None,None]
 p=k/n;den=1+z*z/n;mid=(p+z*z/(2*n))/den;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return [mid-h,mid+h]
def pmf(counts,rates):
 out=np.array([1.])
 for n,p in zip(counts,rates):
  if n:out=np.convolve(out,binom.pmf(np.arange(int(n)+1),int(n),p))
 return out/out.sum()
def mass(v,lo=0,hi=None):return float(v[max(0,lo):None if hi is None else hi+1].sum())
def quant(v,q):return int(np.searchsorted(v.cumsum(),q))
def forecast(census,A,tab,sourcehash,kernelhash):
 rates=np.array(tab[str(A)]['rates'],dtype=float); rates=np.nan_to_num(rates,nan=0.)
 vs=[pmf(census[b],rates[b])for b in range(5)]
 # LATE5 is separable after restricting each bin, then restricting S2.
 restricted=[]
 for b,v in enumerate(vs[:4]):
  w=v.copy();lo,hi=[(0,6),(8,len(v)),(0,24),(28,len(v))][b];w[:lo]=0;w[hi+1:]=0;restricted.append(w)
 joint=np.array([1.]);s2=np.array([1.])
 for w,v in zip(restricted,vs):joint=np.convolve(joint,w);s2=np.convolve(s2,v)
 pl=mass(joint,45,95)*mass(vs[4],0,24)
 tiecm=np.convolve(restricted[0],restricted[1])
 for v in vs[2:4]:tiecm=np.convolve(tiecm,v)
 return dict(A=A,census=census.tolist(),source_hash=sourcehash,kernel_hash=kernelhash,inputs=['depth_census','alphabet','frozen_kernel','source_hash'],bins_mean=[float(np.dot(census[b],rates[b]))for b in range(5)],bins_median=[quant(v,.5)for v in vs],S2_median=quant(s2,.5),S2_mean=float(sum(np.dot(census[b],rates[b])for b in range(4))),S2_pmf=s2.tolist(),LATE5_rate=pl,CMm5_tie_rate=mass(tiecm,45,95),CMm5_graph='NOT_IDENTIFIABLE')
def grade_cell(pred,rows):
 # Mixture distribution for the forecast packet median, not median of means.
 N=len(rows);mix=np.zeros(max(len(p['S2_pmf'])for p in pred))
 for p in pred:mix[:len(p['S2_pmf'])]+=np.array(p['S2_pmf'])/len(pred)
 fm=quant(mix,.5);actual=statistics.median(r['S2']for r in rows);p=statistics.mean(r['LATE5_rate']for r in pred);lo,hi=map(int,binom.ppf([.005,.995],N,p));k=sum(r['LATE5']for r in rows)
 return dict(n=N,forecast_median=fm,measured_median=actual,S2_error=actual-fm,forecast_LATE5=p,measured_LATE5=k,LATE5_99=[lo,hi],passes=abs(actual-fm)<=8 and lo<=k<=hi,measured_bins=[statistics.median(r['bins'][b]for r in rows)for b in range(5)])
