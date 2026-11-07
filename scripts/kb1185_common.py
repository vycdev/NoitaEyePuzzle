"""Task-local tools for the three-action Noita puzzle experiment."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/kb1185';R=ROOT/'results/kbeam_1185_20261107'
for p in (G,R,*[G/x for x in ('tmp','cache','logs','books','inputs','answers','outputs','bin')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1',PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time,unicodedata,urllib.request
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-07T22:38:09+00:00');DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(path,names,ns):
 nodes=[z for z in ast.parse(Path(path).read_text()).body if isinstance(z,(ast.FunctionDef,ast.ClassDef)) and z.name in names];assert {z.name for z in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);row=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
 with (R/'CLOCK1185.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert now<DEADLINE;return row['awake_seconds']
def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('kb1185_*')]+[str(R.relative_to(ROOT))]
 for s in ('notes/KBEAM_20261107.md','notes/pending/step1185_IDEAS_ROWS.md'):
  if (ROOT/s).exists():paths.append(s)
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','KBEAM1185: '+label],check=True)
 for _ in range(16):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Git push retry limit')
defs(ROOT/'scripts/kc1106_model.py',{'recipe','encode','inverse','literal_encode','exhaustive'},globals())
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5
TREE=[(i,j,fork(i,j)) for i,j in itertools.combinations(range(9),2)]
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def child(cmd,cap,tag):
 clock('child_before',tag=tag,cap=cap);assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+15
 log=G/f'logs/{tag}.log';rp=G/f'logs/{tag}.monitor.json'
 with log.open('w') as f:p=subprocess.run([PY,str(ROOT/'scripts/kb1185_limit.py'),'--cap',str(cap),'--memory',str(6*1024**3),'--mode','libproc','--receipt',str(rp),'--',*map(str,cmd)],stdout=f,stderr=subprocess.STDOUT)
 row=read(rp)|dict(tag=tag,log=pin(log),supervisor_returncode=p.returncode)
 with (R/'CHILDREN1185.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 assert row['reason']!='MONITOR_FAULT',row
 return row
if __name__=='__main__':checkpoint(sys.argv[1])
