"""Step945 owned paths, one-worker limits, and stage checkpoints."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/joint_labelprop_20261102/M62D';G=R/'generated'
for n in ['tmp','cache','books','inputs','answers','outputs','controls','tables']:(G/n).mkdir(parents=True,exist_ok=True)
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',PYTHONPYCACHEPREFIX=str(G/'cache'))
sys.dont_write_bytecode=True
import collections,datetime,hashlib,json,math,random,re,time
START=datetime.datetime.fromisoformat('2026-11-02T22:51:34+00:00')
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i]) for i in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20];ABC='abcdefghijklmnopqrstuvwxyz '
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def flatten(x):return sum(x,[])
def split(x):return [list(x[o:o+n]) for o,n in zip(OFF,L)]
def text_packet(x):return [''.join(ABC[a] for a in b) for b in x]
def validate_framing(pt):
 assert list(map(len,pt))==L
 for i,j,f in TREE:assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f],(i,j,f)
 return dict(exact_pairwise_forks=36,lengths=L)
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert 0<=elapsed<12600
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True);return row
def charge(stage,seconds):
 p=R/'MACHINE.jsonl';used=sum(json.loads(s)['seconds'] for s in p.read_text().splitlines()) if p.exists() else 0
 assert used+seconds<=900,('15 machine-minute cap',used,seconds)
 with p.open('a') as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=used+seconds))+'\n')
def allowance(calls=1):
 used=sum(json.loads(s)['seconds'] for s in (R/'MACHINE.jsonl').read_text().splitlines()) if (R/'MACHINE.jsonl').exists() else 0
 assert used+120*calls<900,('Insufficient worst-case numerical budget',used,calls)
