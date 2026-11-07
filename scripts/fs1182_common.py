"""FLEXSOLVE puzzle experiment; no Eye import at module load."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; G=ROOT/'generated/fs1182'; R=ROOT/'results/flexsolve_1182_20261107'
for p in (G,R,*[G/x for x in ('tmp','cache','logs','inputs','outputs','answers','pinned','books')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1',PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time,threading
from functools import lru_cache
PY='/Users/vycdev/eyeloop/venv/bin/python'; START=dt.datetime.fromisoformat('2026-11-07T19:10:03+00:00'); DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113]; ALIGN=[54,57,60,50,52,54,56,58,60]; ABC='abcdefghijklmnopqrstuvwxyz '
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
TREE=[(i,j,24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i,j in itertools.combinations(range(9),2)]
COPIES=[]
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(p,names,ns):
 nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals())
defs(ROOT/'scripts/m102_1181_models.py',{'random_packet','prefix'},globals())
FINITE=read(G/'pinned/finite_tables.json') if (G/'pinned/finite_tables.json').exists() else {}
NAMES=list(FINITE)
@lru_cache(None)
def chart(b):
 if not b:return list(range(83))
 e=next(e for e in range(2*b+1,332) if math.gcd(e,82)==1)
 return [(pow((x+3*b)%83,e,83)+b*b)%83 for x in range(83)]
def physical(name,key,pt):
 T=FINITE[name]['emit'];N=FINITE[name]['next'];out=[]
 assert sorted(key['sigma'])==list(range(83))
 for b,row in enumerate(pt):
  s=0;rr=[]
  for t,a in enumerate(row):
   assert 0<=a<27
   if t in (0,28,36,ALIGN[b]):s=0
   x=T[s][a];s=N[s][a];rr.append(key['sigma'][x if t<49 else chart(b)[x]])
  out.append(rr)
 return out
_lock=threading.Lock()
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),workers=2,library_threads=1,**kw)
 with _lock:
  with (R/'CLOCK1182.jsonl').open('a') as f:f.write(json.dumps(r,sort_keys=True)+'\n')
 print(json.dumps(r),flush=True);assert now<DEADLINE;return r

def child(script,args,cap,tag,memory=6*1024**3):
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+15
 log=G/f'logs/{tag}.log';rp=G/f'logs/{tag}.monitor.json';assert not log.exists(),tag
 with log.open('w') as f:p=subprocess.run([PY,str(ROOT/'scripts/fs1182_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode','libproc','--receipt',str(rp),'--',str(ROOT/script),*map(str,args)],stdout=f,stderr=subprocess.STDOUT)
 row=read(rp)|dict(tag=tag,log=pin(log),receipt=pin(rp),supervisor_returncode=p.returncode)
 with _lock:
  journal=R/'CHILDREN1182.jsonl';part=1
  while journal.exists() and journal.stat().st_size>800000:
   part+=1;journal=R/f'CHILDREN1182_{part:03d}.jsonl'
  with journal.open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 return row

def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('fs1182_*')]+[str(R.relative_to(ROOT)),'notes/FLEXSOLVE_20261107.md','notes/pending/step1182_IDEAS_ROWS.md'];paths=[p for p in paths if (ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','FLEXSOLVE step1182: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retry limit')
if __name__=='__main__':checkpoint(sys.argv[1])
