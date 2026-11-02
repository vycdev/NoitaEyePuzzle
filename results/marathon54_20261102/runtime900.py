"""Task-owned storage; exact named source imports, no Eye reporting stack."""
import os,sys,json,time,datetime,hashlib,math,random,collections,itertools,ctypes as C,types,copy,subprocess,statistics
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
START=datetime.datetime.fromisoformat('2026-11-02T11:52:26+00:00')
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[n]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import numpy as np
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5)for i,j in itertools.combinations(range(9),2)]
FORK={(i,j):f for i,j,f in TREE};OPEN=[max(f for i,j,f in TREE if b in (i,j))for b in range(9)]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(*tags):return int(digest([900,'construction-repair2',*tags])[:16],16)
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 r=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(r)+'\n')
 write(G/'checkpoint.json',r);print(canon(r),flush=True)
 assert elapsed<14400,'four-hour awake cap'
 return r
PINS={};READS=set()
def relocate(name,path):
 p=ROOT/path;PINS[path]=sha(p);READS.add(path)
 m=types.ModuleType(name);m.__file__=str(D/p.name);sys.modules[name]=m
 exec(compile(p.read_bytes(),str(p),'exec'),m.__dict__);return m
def compile_native(src,out):
 PINS[src]=sha(ROOT/src)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/src),'-o',str(G/out)],check=True)
class UF:
 def __init__(self,n=1027):self.p=list(range(n))
 def root(self,a):
  while self.p[a]!=a:self.p[a]=self.p[self.p[a]];a=self.p[a]
  return a
 def union(self,a,b):
  a,b=self.root(a),self.root(b)
  if a!=b:self.p[max(a,b)]=min(a,b)
 def components(self):
  z=collections.defaultdict(list)
  for i in range(len(self.p)):z[self.root(i)].append(i)
  return list(z.values())
_SETUP=False
def setup(build=False):
 global _SETUP,K,IA,DK,B,DOOR,FOLD,SB,SM,CL,PLANS,MODELS,ENC881
 if _SETUP:return
 for p in (G,G/'tmp',G/'cache'):p.mkdir(parents=True,exist_ok=True)
 if build:
  checkpoint('stage2_build_before')
  for src,out in [('results/threaded_ancestry_20261102/native879.cpp','native879.dylib'),('results/k0_redteam_dose_20261102/encoder881.cpp','encoder881.dylib'),('results/alphabet_door_redteam_20261102/native886.cpp','native886.dylib'),('results/marathon53_20261102/source_native878.cpp','source878.dylib')]:compile_native(src,out)
 cm=sys.modules[__name__]
 for n in ('common878','common879','common881','common886','common896','common884'):sys.modules[n]=cm
 K=relocate('laws879','results/threaded_ancestry_20261102/laws879.py')
 IA=relocate('codec878','results/threaded_ancestry_20261102/codec878.py')
 DK=relocate('decoder879','results/threaded_ancestry_20261102/decoder879.py')
 B=relocate('rebuild881','results/threaded_ancestry_20261102/rebuild881.py')
 DOOR=relocate('sampler886','results/alphabet_door_redteam_20261102/sampler886.py')
 FOLD=relocate('fold886','results/alphabet_door_redteam_20261102/rebuild886.py')
 SB=relocate('sb878','results/threaded_ancestry_20261102/sb878.py')
 SM=relocate('small896','results/marathon53_20261102/small896.py')
 CL=relocate('machine884','results/key_schedule_labels_20261102/machine884.py')
 PLANS=read(ROOT/'results/key_schedule_labels_20261102/SOURCE_PLANS.json')
 MODELS=read(ROOT/'results/key_schedule_labels_20261102/SOURCE_MODELS.json')
 SB.plan=lambda:SB.PLAN if SB.PLAN is not None else (_ for _ in ()).throw(PermissionError('explicit synthetic plan required'))
 ENC881=C.CDLL(str(G/'encoder881.dylib'));ENC881.sample881.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_uint32,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p]
 _SETUP=True
 if build:
  for p in ('results/key_schedule_labels_20261102/SOURCE_PLANS.json','results/key_schedule_labels_20261102/SOURCE_MODELS.json'):PINS[p]=sha(ROOT/p)
  write(D/'INPUT_PINS.json',PINS);checkpoint('stage2_build_complete')
KEYBASE={}
def bases(jobs,tag):
 folder=G/tag;folder.mkdir(exist_ok=True)
 path=ROOT/'results/threaded_ancestry_20261102/keys879.cjs'
 PINS[str(path.relative_to(ROOT))]=sha(path)
 if(folder/'bases.jsonl').exists():assert read(folder/'jobs.json')==jobs,'key cache namespace mismatch'
 else:
  write(folder/'jobs.json',jobs)
  with(folder/'node.log').open('w')as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(path),str(folder/'jobs.json'),str(folder/'bases.jsonl')],stdout=f,stderr=subprocess.STDOUT,check=True)
 for line in(folder/'bases.jsonl').open():
  z=json.loads(line);KEYBASE[z['trial']]=z
 assert all(z['trial']in KEYBASE for z in jobs),'incomplete key cache'
def key(trial,A,m):
 if m=='I_ARC':k=dict(IA.make_key(trial,A),kind='IRREG',guard=False,window=3,form=0)
 elif m in ('K_N1','W_N1'):k=K.configure(K.tape(KEYBASE[trial],1,'K'if m=='K_N1'else'W'),3,3)
 elif m=='B2':k=dict(SM.expand(SM.sample('B2',trial,A)),window=3,form=0)
 elif m=='CL1':
  b=CL.basekey(seed('CL1-frame',trial,A),A);c=CL.schedule('CL1',b,seed('CL1-schedule',trial,A));U=[[(v+1)%83 for v in row]for row in CL.maps(c)]
  k=dict(deck=c['D'],read=c['read'],S=[(p+1)%83 for p in range(83)],actions=U,d=3,window=3,form=0,kind='IRREG',guard=False)
 elif m=='K0P':
  k=B.frame(A,random.Random(seed('K0P-frame',trial,A)),False);wf,wn=B.supports(k['S'],k['read'],set(k['F']))
  aa=(C.c_int*(83*A))();tt=(C.c_int*(16*A))();at=(C.c_int*A)()
  status=ENC881.sample881(K.ints(k['S']),K.ints(k['read']),A,K.ints(wf),len(wf),K.ints(wn),len(wn),B.Stream(trial).s,0,0,aa,tt,at)
  assert status==0,('K0P construction',status)
  k.update(actions=[list(aa[83*a:83*(a+1)])for a in range(A)],kind='K0',d=0,window=0,form=0,guard=True)
 elif m in ('AK03_A22','AW03_A22'):
  assert A==22;k=DOOR.build(A,'K'if m.startswith('AK')else'W',trial);DOOR.audit(k);k.update(d=0,window=3,form=0,guard=True)
 else:raise ValueError(m)
 k.update(machine=m,spare=next(p for p in range(83)if p not in k['read']))
 assert not k.get('not_built'),k
 return k
def cipher(pt,k,audit=False):
 deck,bank,U,S=map(K.ints,[k['deck'],k['read'],sum(k['actions'],[]),k['S']]);out=[];guards=[]
 for p in pt:
  c=(C.c_int*len(p))();ng=C.c_int();ns=C.c_int()
  rc=K.LIB.encode879(K.ints(p),len(p),deck,bank,U,S,len(k['read']),k['d'],k['window'],k.get('form',0),int(k['guard']),k['spare'],k.get('table_seed',0),c,C.byref(ng),C.byref(ns))
  assert rc==0,('encode',rc);v=list(c);out.append(v);guards.append([ng.value,ns.value])
  if audit:assert DK.decode(v,k)==(p,ng.value,ns.value),'inverse decoding'
 assert all(a!=b for s in out for a,b in zip(s,s[1:])),'adjacent double'
 return out,guards
PLAN_PINS={}
def source(text,trial,index):
 p=ROOT/'results/k0_redteam_dose_20261102/generated/plans'/f'REAL_{index%128}.json'
 if not p.exists():p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/p.relative_to(ROOT)
 real=read(p);PLAN_PINS[str(p)]=sha(p)
 assert real['ids']==PLANS['SB3L']['ids'],'881 REAL != committed SB3L partition'
 SB.PLAN=real if text=='SB3L'else dict(PLANS['FSL'],edges=[(g[0],p)for g in PLANS['FSL']['groups']for p in g[1:]])
 for attempt in range(100):
  z=SB.generate(trial+attempt*1000000,index)
  if not z['reject_no24']:
   z.update(attempts=attempt+1,text=text,source_hash=digest(z['pt']),plan_hash=digest(SB.PLAN),real_plan_path=str(p));return z
 raise ValueError('source rejection cap')
def machine_text(s,m):
 if not m.endswith('A22'):return s['pt']
 if s['language']=='en':
  pt=[[FOLD.FI.index(FOLD.EN[a])for a in p]for p in s['pt']]
 else:pt=s['pt']
 return FOLD.fold(pt,'fi')
def rows(path):
 with Path(path).open()as f:
  for l in f:yield json.loads(l)
