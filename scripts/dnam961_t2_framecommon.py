"""Owned step950 accounting; synthetic-only until committed Stage5 release."""
import os,sys,json,time,datetime,hashlib,itertools,math,random,ctypes as C,subprocess,functools,collections,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/deck_naming_961_20261103/T2/frame';G=ROOT/'results/deck_naming_961_20261103/generated/t2/frame'
START=datetime.datetime.fromisoformat('2026-11-03T04:25:06+00:00')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
for p in [R,G,G/'tmp',G/'cache',G/'books']:p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
L=[98,102,117,101,136,123,118,119,113];RULES=['T1','H2','H3','B3','L1','B2'];ROUTES=list(itertools.permutations(range(6)));ABC='abcdefghijklmnopqrstuvwxyz '
# Rank is fixed before any timing. Offsets mean unobserved pure rotations, no hidden plaintext.
VARIANTS=[dict(id='K0',rank=1,keep0=True,groups=[[b]for b in range(9)],offsets='zero',bits=0,why='The original first face may be ciphertext rather than metadata.'),dict(id='PR',rank=2,keep0=False,groups=[[0,1],[2,3],[4,5],[6,7],[8]],offsets='zero',bits=0,why='Each east/west pair may share one state and restart at the next pair.'),dict(id='CP',rank=3,keep0=False,groups=[list(range(9))],offsets='zero',bits=0,why='A single continuous sender state may span pair-interleaved bodies.'),dict(id='CE',rank=4,keep0=False,groups=[[0,2,4,6,8,1,3,5,7]],offsets='zero',bits=0,why='A continuous sender may write all east bodies before all west bodies.'),dict(id='O1',rank=5,keep0=False,groups=[[b]for b in range(9)],offsets='common',bits=1,why='The shared initial state may be advanced by one unseen rotation (0 or 1).'),dict(id='O9',rank=6,keep0=False,groups=[[b]for b in range(9)],offsets='independent',bits=9,why='Each body may start after 0 or 1 unseen pure rotations independently.'),dict(id='EW',rank=7,same=True,why='Reordering independent reset bodies only permutes a conjunction and its output coordinates.'),dict(id='NR',rank=8,same=True,why='Removing a leading-82 assertion changes no engine constraint: the 946 engine never asserts a ciphertext value of 82.')]
V={v['id']:v for v in VARIANTS}
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def used():return sum(json.loads(x)['seconds']for x in(R/'MACHINE.jsonl').read_text().splitlines())if(R/'MACHINE.jsonl').exists()else 0

def clock(stage,**extra):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<12600,'AWAKE_CAP'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,machine_seconds=used(),**extra)
 with(R/'CLOCK.jsonl').open('a')as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True)
def charge(stage,seconds):
 with(R/'MACHINE.jsonl').open('a')as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=used()+seconds))+'\n')
 assert used()<=7200,'120_MACHINE_MINUTE_CAP'
def stage(name,fn):
 clock(name+'_before');t=time.monotonic()
 try:return fn()
 finally:charge(name,time.monotonic()-t);clock(name+'_checkpoint')
def arr(xs):return(C.c_int*len(xs))(*xs)
def lengths(v):return[n+int(v.get('keep0',False))for n in L]
def segments(packet,v):return[sum((packet[b]for b in group),[])for group in v['groups']]
def unsegments(seq,v):
 result=[None]*9;ls=lengths(v)
 for data,group in zip(seq,v['groups']):
  at=0
  for b in group:result[b]=data[at:at+ls[b]];at+=ls[b]
 return result

def key(seed,A=27):
 rng=random.Random(seed);return[rng.randrange(A)for _ in range(6)]+[rng.randrange(1,83),rng.randrange(83)]

from dnam961_common import clock,charge,used
