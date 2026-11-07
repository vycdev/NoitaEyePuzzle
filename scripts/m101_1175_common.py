"""MARATHON101 owned puzzle-research storage; import never reads Eye input."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/m101_1175';R=ROOT/'results/marathon101_1175_20261107'
for p in (G,R,*[G/x for x in ('tmp','cache','logs','books','inputs','answers','outputs','pinned')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1',PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time
from functools import lru_cache
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-07T13:28:56+00:00');DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60];OPEN=[24,24,24,5,9,5,20,20,20];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
TREE=[(i,j,24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i,j in itertools.combinations(range(9),2)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(p,names,ns):
 nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals())
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);row=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),method='Every elapsed second charged on owner-declared nonsleeping Mac',numerical_workers=1,threads=1,**kw)
 with (R/'CLOCK1175.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert now<DEADLINE;return row

def child(script,args,cap,tag,memory=6*1024**3):
 clock('child_before',tag=tag,cap=cap)
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+20
 attempts=[]
 for i,mode in enumerate(('libproc','libproc','self')):
  log=G/f'logs/{tag}_{i}.log';rp=G/f'logs/{tag}_{i}.monitor.json'
  with log.open('w') as f:p=subprocess.run([PY,str(ROOT/'scripts/m101_1175_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode',mode,'--receipt',str(rp),'--',str(ROOT/script),*map(str,args)],stdout=f,stderr=subprocess.STDOUT)
  row=read(rp)|dict(tag=tag,attempt=i,mode=mode,log=pin(log),receipt=pin(rp),supervisor_returncode=p.returncode);attempts.append(row)
  with (R/'CHILDREN1175.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  if row['reason']!='MONITOR_FAULT':return row
 raise RuntimeError('Supervisor and self-report fallback failed')
def fold():
 p=ROOT/'notes/IDEAS.md';body=p.read_bytes();rows=read(R/'LEDGER_FOLD1175.json').get('files',[]) if (R/'LEDGER_FOLD1175.json').exists() else []
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_bytes();info=pin(q);marker=f'\n\n<!-- FOLDED1175 {q.name} {info["sha256"]} -->\n'.encode();body+=marker+raw+b'\n';assert body[body.index(marker)+len(marker):][:len(raw)]==raw;rows.append(info);q.unlink()
 p.write_bytes(body);write(R/'LEDGER_FOLD1175.json',dict(files=rows,byte_verified=True,requested=['step1172_IDEAS_ROWS.md','step1174_IDEAS_ROWS.md']))
def mapchecks():
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('m101_1175_*')]+[str(R.relative_to(ROOT)),'notes/MARATHON101_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']
 paths+=subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md'],text=True).splitlines()
 paths=[p for p in paths if (ROOT/p).exists() or subprocess.check_output(['git','ls-files','--',p],text=True).strip()]
 subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','MARATHON101 step1175: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retry limit')
if __name__=='__main__':checkpoint(sys.argv[1])
