"""Path-only946 common copy for the offline957 slot; metadata stays frozen946."""
import os, sys, json, time, datetime, hashlib, random, math, collections, itertools, re, functools, ctypes as C, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/a27_speed_20261102'; G=Path(os.environ['NOITA_EYE957_SLOT_ROOT']).resolve()
assert G.is_relative_to((ROOT/'results/a27_eye_run_957_20261103/generated').resolve()),'OWNED_SLOT_ROOT_ONLY'
START=datetime.datetime.fromisoformat('2026-11-02T22:07:17+00:00')
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[name]='1'
sys.dont_write_bytecode=True
for p in (R,G,G/'tmp',G/'cache',G/'books'):p.mkdir(parents=True,exist_ok=True)
os.environ.update(CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113]; OFF=[sum(L[:i])for i in range(9)]
RULES=['T1','H2','B3','L1','B2','H3']; ALLRULES=['T1','H2','H3','B3','L1','B2']; WRONG={'T1':'H2','H2':'B3','B3':'L1','L1':'B2','B2':'L1','H3':'T1'}
ROUTES=list(itertools.permutations(range(6)))
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5)for i,j in itertools.combinations(range(9),2)]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<12600,'3.5_HOUR_CAP'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with(R/'CLOCK.jsonl').open('a')as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True)
def used():return sum(json.loads(s)['seconds']for s in(R/'MACHINE.jsonl').read_text().splitlines())if(R/'MACHINE.jsonl').exists()else 0
def charge(stage,seconds,**kw):
 total=used()+seconds
 with(R/'MACHINE.jsonl').open('a')as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=total,**kw))+'\n')
 assert total<=6000,'100_MACHINE_MINUTES_CAP'
def sample(A,seed):
 r=random.Random(seed);return dict(A=A,w=[r.randrange(A)for _ in range(6)],mul=r.randrange(1,83),off=r.randrange(83))
def params(k,rule):return dict(A=k['A'],law=rule,word=k['w'],label_multiplier=k['mul'],label_offset=k['off'],counter=0,table=[])
def alphabet(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå'if A==30 else '')+' '
def split(xs):return [list(xs[o:o+n])for o,n in zip(OFF,L)]
def normalize(text,A):return ' '.join(re.sub('[^'+alphabet(A)[:-1]+']+',' ',text.lower()).split())
def encode(pt,k):
 out=[];A=len(k['read'])
 for text in pt:
  deck=k['deck'][:];body=[]
  for t,a in enumerate(text):
   body.append(deck[k['read'][(a+sum(x+1 for x in text[max(0,t-3):t]))%A]])
   pull=k['S']if t<3 else k['actions'][text[t-3]];deck=[deck[p]for p in pull]
  out.append(body)
 return out
def decode(cipher,k):
 out=[];A=len(k['read']);bank={p:a for a,p in enumerate(k['read'])}
 for body in cipher:
  deck=k['deck'][:];text=[]
  for t,c in enumerate(body):
   p=deck.index(c)
   if p not in bank:return None
   a=(bank[p]-sum(x+1 for x in text[max(0,t-3):t]))%A;text.append(a)
   pull=k['S']if t<3 else k['actions'][text[t-3]];deck=[deck[p]for p in pull]
  out.append(text)
 return out
def form():return read(R/'MAP_COORDINATES.json')

OLD936=ROOT/'results/a30_legal_gate_20261102'
OLD939=ROOT/'results/a30_legal_rules4_20261102'
def oldroot(rule):return OLD936 if rule in ('B2','H3')else OLD939
def stage(name,func):
 clock(name+'_before');t=time.monotonic()
 try:return func()
 finally:charge(name,time.monotonic()-t);clock(name+'_checkpoint',machine_seconds=used())
