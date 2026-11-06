"""Independent unary contradiction certificates for Noita puzzle designs."""
import os, sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/ph1102'
R=ROOT/'results/phasefork_1102_20261106'
for p in [G,R,*[G/s for s in ['tmp','cache','books','inputs','answers','outputs','controls']]]:p.mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, copy, datetime as dt, hashlib, itertools, json, math, random, re, subprocess, time
from functools import lru_cache
START=dt.datetime.fromisoformat('2026-11-06T03:34:33+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
TABLE_SHA='5d1340fbcfc43f6406136809f4f3dd4edbe33a2b9d649a3ba95ffe1dfb55426a'
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
CAP=120;LIMIT=65536
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/','m69_queue_1082','tolerant','op1099','ls1101','job_copy','job-copy']
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),sha256=sha(p),bytes=p.stat().st_size)
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();x=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,workers=1,threads=1,**kw)
 with (R/'CLOCK1102.jsonl').open('a') as f:f.write(canon(x)+'\n')
 print(canon(x),flush=True);assert elapsed<12600,'3.5 hour hard time limit';return elapsed
def checkpoint(message,extra=()):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('ph1102*')]+[str(R.relative_to(ROOT))]+list(extra)
 subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
 subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
 subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
 if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','Step1102: '+message],cwd=ROOT,check=True)
 for attempt in range(30):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True);time.sleep(2)
 raise RuntimeError('Git delivery retries exhausted')
def pushed(p):
 raw=subprocess.check_output(['git','show','origin/main:'+str(Path(p).relative_to(ROOT))],cwd=ROOT);assert hashlib.sha256(raw).hexdigest()==sha(p)
def fold():
 p=ROOT/'notes/IDEAS.md';raw=p.read_bytes();rows=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=q.read_bytes();dest=G/'ledger_fold_payloads'/q.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
  if b not in raw:raw+=b'\n\n'+b
  rows.append(dict(path=str(q.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),verbatim=b in raw));q.unlink()
 if rows:p.write_bytes(raw)
 dest=R/'LEDGER_FOLD1102.json';old=read(dest)['rows'] if dest.exists() else [];write(dest,dict(rows=old+rows,undelivered_not_waited_for=True));return rows
def mapcheck():
 subprocess.run([PY,'-B','scripts/build_research_map.py'],cwd=ROOT,check=True);subprocess.run(['node','tests/test_research_map.cjs'],cwd=ROOT,check=True)
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(x):
 seen={};return [seen.setdefault(v,len(seen)) for v in x]
