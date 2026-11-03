"""Serial puzzle experiment utilities, with no historical-runtime imports."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/marathon68c_982_20261103';GEN=OUT/'generated'
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),CLANG_MODULE_CACHE_PATH=str(GEN/'cache/clang'))
sys.dont_write_bytecode=True
import json,hashlib,time,datetime,subprocess,random,resource,math,collections,re,ctypes as C
START=1793730621.0 # 2026-11-03T18:30:21Z
RULES=['T1','H2','H3','B3','L1','B2'];OPEN=[24,24,24,5,9,5,20,20,20];L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:b])for b in range(9)]
SHAPES={'S2':[2*n for n in OPEN],'S15':[(3*n+1)//2 for n in OPEN],'SE':[48,48,48,5,9,5,20,20,20],'SEW':[48,48,48,5,9,5,40,40,40],'S37':[37]*9}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def save(p,x):Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def log(p,x):
 with Path(p).open('a')as f:f.write(json.dumps(x,sort_keys=True,ensure_ascii=False)+'\n')
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()
_machine_total=sum(r['wall_seconds']for r in map(json.loads,(OUT/'MACHINE982.jsonl').read_text().splitlines()))if(OUT/'MACHINE982.jsonl').exists()else 0.
def used():return _machine_total
def charge(name,t):
 global _machine_total
 _machine_total+=t;log(OUT/'MACHINE982.jsonl',dict(name=name,wall_seconds=t))
def boundary(stage):
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=time.time()-START,machine_seconds=used());log(OUT/'CLOCK982.jsonl',row);print(json.dumps(row),flush=True);assert row['awake_seconds']<14400;return row
def alphabet(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå'if A==30 else '')+' '
def domains(A,R):return[list(range(n))for n in([A]*6 if R in['T1','B2']else[12]*6 if R=='H2'else[3]*3+[4]*3 if R=='H3'else[13]*6 if R=='B3'else[16]*6)]
def flatten(x):return [v for row in x for v in row]
def split(x):return[x[o:o+n]for o,n in zip(OFF,L)]
def pattern(x):
 d={};return[d.setdefault(v,len(d))for v in x]
def framing(x):
 assert list(map(len,x))==L
 assert all(0<=v<83 for row in x for v in row)
 assert all(a!=b for row in x for a,b in zip(row,row[1:]))
 for b in range(9):
  for c in range(b+1,9):
   n=24 if b<3 and c<3 else 2 if b<3 else 20 if b>=6 else 9 if b in(4,6,7,8)and c in(4,6,7,8)else 5
   assert x[b][:n]==x[c][:n]and x[b][n]!=x[c][n]
