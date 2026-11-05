"""Step1085 puzzle research: owned paths, one numerical worker, no Eye import."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/copytransport_1085_20261105';G=ROOT/'generated/ct1085'
for p in [R,G,*[G/s for s in ['tmp','cache','books','inputs','answers','outputs']]]:p.mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1',SQLITE_TMPDIR=str(G/'tmp'))
import ast,collections,copy,ctypes as C,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time,unicodedata,urllib.request
START=dt.datetime.fromisoformat('2026-11-05T20:47:50+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
OLD=ROOT/'results/free_select_1076_20261105';OG=ROOT/'generated/fs1076'
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
MODELS=['REGISTER','AUTOGRAPH','TOPDECK','ARC3']; ALPH=ABC
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
V3_SHA='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j))for i in range(9)for j in range(i+1,9)]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb')as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),sha256=sha(p),bytes=p.stat().st_size)
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);s=(now-START).total_seconds();x=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,workers=1,threads=1,**kw)
 with(R/'CLOCK1085.jsonl').open('a')as f:f.write(canon(x)+'\n')
 print(canon(x),flush=True);assert s<12600,'210-minute hard limit';return s
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
 assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def checkpoint(message,extra=()):
 paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('ct1085_*')]+[str(R.relative_to(ROOT))]+list(extra)
 subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
 subprocess.run([PY,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
 subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 for attempt in range(6):
  commit=subprocess.run(['git','-c','pack.threads=1','commit','-m','Step1085 copy transport: '+message],cwd=ROOT,text=True,capture_output=True)
  if commit.returncode==0:
   print(commit.stdout,flush=True);break
  if 'index.lock'in commit.stderr and attempt<5:
   print('Transient own-repository Git lock; waiting5seconds before commit retry.',flush=True);time.sleep(5);continue
  raise RuntimeError(commit.stdout+commit.stderr)
 for attempt in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT).returncode==0:return subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','--autostash','origin','main'],cwd=ROOT,check=True)
  time.sleep(min(2+attempt,10))
 raise RuntimeError('Concurrent push retries exhausted')
def pushed(p):
 rel=str(Path(p).relative_to(ROOT));raw=subprocess.check_output(['git','show','origin/main:'+rel],cwd=ROOT);assert hashlib.sha256(raw).hexdigest()==sha(p),('NOT_PUSHED',rel)
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def pattern(x):
 seen={};return [seen.setdefault(v,len(seen))for v in x]
def structural(ct):
 f=collections.Counter(sum(ct,[]));n=sum(map(len,ct));return dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==k for i,j,k in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(f),pearson=sum((f[i]-n/83)**2/(n/83)for i in range(83)),max_count=max(f.values()))
