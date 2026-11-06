"""Step 1096 synthetic Noita deck puzzle study; one serial numerical worker."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/opentree_1096_20261106';G=ROOT/'generated/ot1096'
for p in [R,G,*[G/s for s in ['tmp','cache','books','inputs','answers','outputs']]]:p.mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast,collections,copy,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time,unicodedata,urllib.request
START=dt.datetime.fromisoformat('2026-11-06T02:17:26+00:00');PY=sys.executable
OLD=ROOT/'results/free_select_1076_20261105'
ABC=ALPH='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f';V3_SHA='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j))for i in range(9)for j in range(i+1,9)]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);s=(now-START).total_seconds();x=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,workers=1,threads=1,**kw)
 dest=(G/'CLOCK_EYE_CALLS1096.jsonl')if stage in ['call_before','call_after']and str(kw.get('label','')).startswith('eye_')else(R/'CLOCK1096.jsonl')
 with dest.open('a')as f:f.write(canon(x)+'\n')
 print(canon(x),flush=True);assert s<12600,'210-minute hard limit';return s

def checkpoint(message,extra=()):
 paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('ot1096_*')]+[str(R.relative_to(ROOT))]+[str((G/'.gitignore').relative_to(ROOT))]+list(extra)
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','Step1096 crib decks: '+message],check=True)
 for attempt in range(6):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
  if attempt<5:time.sleep(min(5+5*attempt,30))
 raise RuntimeError('Concurrent delivery retry cap')
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def pattern(x):
 d={};return [d.setdefault(v,len(d))for v in x]
def structural(ct):
 f=collections.Counter(sum(ct,[]));n=sum(map(len,ct));return dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==k for i,j,k in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for r in ct for a,b in zip(r,r[1:])),labels=len(f),pearson=sum((f[i]-n/83)**2/(n/83)for i in range(83)))
