"""Owned ZSUCC puzzle experiment; one numerical worker, all elapsed time charged."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/zs1167';R=ROOT/'results/zsucc_1167_20261107'
for p in (G,R,G/'tmp',G/'cache',G/'logs',G/'books',G/'inputs',G/'answers',G/'outputs'):p.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-07T06:03:47+00:00');DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20];ABC='abcdefghijklmnopqrstuvwxyz '
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(p,names,ns):
 nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,numerical_workers=1,threads=1,**kw)
 with (R/'CLOCK1167.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);assert now<DEADLINE;return elapsed

def child(script,args,cap,tag,memory=6*1024**3):
 clock('child_before',tag=tag,cap=cap);assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+20
 for attempt,mode in enumerate(('libproc','libproc','self')):
  log=G/'logs'/f'{tag}_{attempt}.log';rp=G/'logs'/f'{tag}_{attempt}.monitor.json'
  cmd=[PY,str(ROOT/'scripts/cm1164_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode',mode,'--receipt',str(rp),'--',str(ROOT/script),*map(str,args)]
  with log.open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
  row=read(rp)|dict(tag=tag,attempt=attempt,mode=mode,log=pin(log),receipt=pin(rp),supervisor_returncode=p.returncode)
  with (R/'CHILDREN1167.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  if row['reason']!='MONITOR_FAULT':return row
 raise RuntimeError('Own-child monitor fault')
def mapchecks():
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('zs1167_*')]+[str(R.relative_to(ROOT)),'notes/ZSUCC_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html','.gitignore','notes/pending/step1160_IDEAS_ROWS.md','notes/pending/step1162_IDEAS_ROWS.md']
 pending=subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md'],text=True).splitlines()
 paths += [p for p in pending if not re.search(r'step(?:1165|1166)_',p)]
 tracked=set(subprocess.check_output(['git','ls-files','--',*paths],text=True).splitlines());paths=[p for p in paths if (ROOT/p).exists() or p in tracked]
 subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','ZSUCC step1167: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retry limit')
if __name__=='__main__':checkpoint(sys.argv[1])
