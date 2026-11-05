"""Step 1067: fixed-crib Noita puzzle legality only, one numerical worker."""
import sys, os
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/marathon83_1067_20261105';G=R/'generated/m83_1067'
for d in ['tmp','cache','books','inputs','outputs','answers','tables']:(G/d).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import json,hashlib,datetime as dt,time,subprocess,random,re,ast,collections,itertools,ctypes as C,shutil,urllib.request,unicodedata,copy,select,resource
START=dt.datetime.fromisoformat('2026-11-05T11:22:09+00:00')
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20];SHAPE=[24,24,0,0,0,0,0,0,0]
ABC={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(v):return hashlib.sha256(canon(v).encode()).hexdigest()
def write(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):return dict(path=str(p),sha256=sha(p),bytes=Path(p).stat().st_size)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);m=(now-START).total_seconds()/60;z=dict(stage=stage,utc=now.isoformat(),charged_awake_minutes=m,**kw)
 with(R/'CLOCK1067.jsonl').open('a')as f:f.write(canon(z)+'\n')
 print(canon(z),flush=True);assert m<200;return m
def locate(rel):
 for i in range(1,16):
  p=ROOT.with_name('NoitaEyePuzzle'if i==1 else f'NoitaEyePuzzle-lane{i}')/rel
  if p.is_file():return p
 raise FileNotFoundError(rel)
def definitions(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert{n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
definitions(ROOT/'scripts/rt1052_sources.py',{'lcp','target_lcp'},globals())
definitions(ROOT/'scripts/rt1052_physical.py',{'keyspace','encrypt','decode_legal','accept'},globals())
def framing(text):
 assert list(map(len,text))==L
 assert all(lcp(text[i],text[j])==target_lcp(i,j)for i,j in itertools.combinations(range(9),2))
def encode(p):
 a=p['a'];dom=p.get('domains',[list(range(a)),list(range(a)),[0],[0]])
 z=[83,a,9,p.get('cap',60),0,0,0,1067000000,0]
 for d in dom:z.extend([len(d),*d])
 z.extend(p.get('q',[-1]*83))
 for row,cr in zip(p['ct'],p['cr']):z.extend([len(row),len(cr),*row,*cr])
 return ' '.join(map(str,z))+'\n'
def checkpoint(message,paths):
 subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
 subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
 subprocess.run(['git','-c','pack.threads=1','commit','-m',message],cwd=ROOT,check=True)
 for attempt in range(8):
  z=subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT)
  if z.returncode==0:return subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
 raise RuntimeError('push exhausted')
