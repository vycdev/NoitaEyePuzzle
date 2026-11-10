"""POSTDIVTEXT1274: public puzzle agreement, supplied-key synthetic controls only."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/pq1274';R=ROOT/'results/postdivtext_1274_20261110'
START=dt.datetime.fromisoformat('2026-11-10T20:07:58+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
for p in (G/'tmp',G/'cache',G/'frozen',G/'books',G/'outputs',R):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',PYTHONPYCACHEPREFIX=str(G/'cache'),NUMBA_CACHE_DIR=str(G/'cache'))
L=[98,102,117,101,136,123,118,119,113];N=83;A=27;READERS=[3*a for a in range(A)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
LAWS=['C0nd','L1249','W4','W8']
MODELS=['P','T1','T2','T3','T4','T5','T6']
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);free=shutil.disk_usage(ROOT).free
 x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),free_bytes=free,**kw)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(stage,round(x['charged_awake_seconds'],3),kw,flush=True)
 assert x['charged_awake_seconds']<9000,'2.5_HOUR_CAP'
 assert free>=6*2**30,'DISK_BELOW_6_GIB'
 return x
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def inverse(p):
 q=[0]*len(p)
 for i,j in enumerate(p):q[j]=i
 return q
def compose(p,q):return [p[q[i]] for i in range(len(p))]
def key_factory():
 ns=dict(globals())
 for name,ff in [('kc1152_models.py',{'readers','banks'}),('tc2_1165_models.py',{'defect','endpoint','legal','pulls','uniform_key'}),('wd1259_model.py',{'wide_local','wide_legal','wide_key'}),('ws1262_common.py',{'key'})]:defs(G/'frozen'/name,ff,ns)
 return ns['key']
# Preserve predecessor definitions exactly while avoiding its historical runtime.
for _name in ('opening','lcp','encode','physical'):
 defs(ROOT/'scripts/pd1272_common.py',{_name},globals())
PAIRS=[(i,j,opening(i,j)) for i in range(9) for j in range(i+1,9)]
DEDUP=[min((i,j,l) for i,j,l in PAIRS if l==d) for d in (2,5,9,20,24)]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
def statistic(ct):
 primary=sum(ct[i][t]==ct[j][t] for i,j,l in DEDUP for t in range(l,l+16))
 leave=sum(ct[i][t]==ct[j][t] for i,j,l in DEDUP if (i,j)!=(0,1) for t in range(l,l+16))
 raw=sum(ct[i][t]==ct[j][t] for i,j,l in PAIRS for t in range(l,l+16))
 return [primary,raw,leave]
def corpora(file=None):
 out=collections.defaultdict(list)
 for b in read(file or R/'SOURCES.json')['books']:
  assert pin(ROOT/b['body']['path'])==b['body']
  s=unicodedata.normalize('NFKD',(ROOT/b['body']['path']).read_text().lower());s=''.join(c for c in s if not unicodedata.combining(c));s=re.sub('[^a-z]+',' ',s).strip()
  out[b['language'].lower()].append([26 if c==' ' else ord(c)-97 for c in s])
 return out
def child(script,args=(),cap=300,tag='child'):
 clock('before_'+tag,args=list(args));begin=time.monotonic()
 remaining=8800-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
 assert remaining>0,'CLOSEOUT_RESERVE'
 with (G/'outputs'/(tag+'.log')).open('w') as f:
  p=subprocess.Popen([PY,'-B',str(ROOT/'scripts'/script),*map(str,args)],stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy())
  try:rc=p.wait(timeout=min(cap,remaining))
  except subprocess.TimeoutExpired:
   p.terminate()
   try:p.wait(timeout=2)
   except subprocess.TimeoutExpired:p.kill();p.wait()
   raise
  finally:
   if p.poll() is None:p.kill();p.wait()
 row=dict(tag=tag,script=script,args=list(args),seconds=time.monotonic()-begin,returncode=rc,reaped=True,log=pin(G/'outputs'/(tag+'.log')))
 with (R/'CHILDREN.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 assert rc==0,row
 clock('after_'+tag)
