"""Owned964 paths/accounting; frozen946 scientific helpers remain unchanged."""
import os,sys,json,time,datetime,hashlib,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/b2_eye_964_20261103';G=R/'generated'
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
sys.dont_write_bytecode=True
for p in [R,G,G/'books',G/'tmp',G/'cache']:p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,z):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(z,sort_keys=True,indent=2)+'\n');q.replace(p)
def total_used():
 p=ROOT/'results/joint_long_964_20261103/MACHINE.jsonl';return sum(json.loads(s)['seconds']for s in p.read_text().splitlines())if p.exists()else 0
used=total_used
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);secs=(now-datetime.datetime.fromisoformat('2026-11-03T06:23:03+00:00')).total_seconds();assert secs<12600
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=secs,machine_seconds=total_used(),**kw)
 with(R/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True)
def charge(stage,seconds,**kw):
 p=ROOT/'results/joint_long_964_20261103/MACHINE.jsonl';total=total_used()+seconds
 with p.open('a')as f:f.write(json.dumps(dict(stage=stage,seconds=seconds,total_seconds=total,**kw))+'\n')
 assert total<=9000

def setup():
 import a27_speed946_common as common
 common.G=G
 import a27_eye957_v3collect as v3
 sys.modules['a27_speed946_v3collect']=v3
 return common
sys.modules['a27_eye947_common']=sys.modules[__name__]
