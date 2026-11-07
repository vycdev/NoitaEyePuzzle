"""Step 1170 puzzle research: owned storage, one worker, timed own children."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; G=ROOT/'generated/em1170'; R=ROOT/'results/emdec_1170_20261107'
for p in (G,R,*[G/x for x in ('tmp','cache','logs','books','inputs','answers','outputs')]):p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),MPLCONFIGDIR=str(G/'cache/matplotlib'),PIP_CACHE_DIR=str(G/'cache/pip'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time
PY='/Users/vycdev/eyeloop/venv/bin/python'; START=dt.datetime.fromisoformat(os.environ.get('EM1170_REPLAY_UTC_START','2026-11-07T09:26:40+00:00')); DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20];ABC='abcdefghijklmnopqrstuvwxyz '
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(p,names,ns):
 nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
defs(ROOT/'scripts/zs1167_solver.py',{'bank','draw','emit','verify','prefix','serialize','decode'},globals())
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,numerical_workers=1,threads=1,**kw)
 with (R/'CLOCK1170.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert now<DEADLINE;return elapsed
def child(script,args,cap,tag,memory=6*1024**3):
 clock('child_before',tag=tag,cap=cap);assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+20
 for attempt in range(2):
  log=G/'logs'/f'{tag}_{attempt}.log';rp=G/'logs'/f'{tag}_{attempt}.monitor.json'
  cmd=[PY,str(ROOT/'scripts/cm1164_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode','libproc','--receipt',str(rp),'--',str(ROOT/script),*map(str,args)]
  with log.open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
  row=read(rp)|dict(tag=tag,attempt=attempt,log=pin(log),receipt=pin(rp),supervisor_returncode=p.returncode)
  with (R/'CHILDREN1170.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  if row['reason']!='MONITOR_FAULT':return row
 raise RuntimeError('Libproc own-child monitoring unavailable')
def mapchecks():
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('em1170_*')]+[str(R.relative_to(ROOT)),'notes/EMDEC_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html','.gitignore']
 paths += [p for p in subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md'],text=True).splitlines() if not (ROOT/p).exists()]
 paths=[p for p in paths if (ROOT/p).exists() or subprocess.check_output(['git','ls-files','--',p],text=True).strip()]
 subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','EMDEC step1170: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retry limit')
if __name__=='__main__':checkpoint(sys.argv[1])
