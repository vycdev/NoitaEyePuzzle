"""Serial, task-local IO for the Finnish CL puzzle experiment."""
import sys
sys.dont_write_bytecode = True
import os, json, hashlib, datetime as dt, time, subprocess, random, itertools, re, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/finnish_cl_1041_20261105'; G=R/'generated'
START=dt.datetime.fromisoformat('2026-11-05T00:38:17+00:00')
ALPH='abcdefghijklmnopqrstuvwxyzäöå '
SHAPE=[24,24,24,5,9,5,20,20,20]
LENGTHS=[98,102,117,101,136,123,118,119,113]
for d in ('tmp','cache','inputs','outputs','answers','books','models'):(G/d).mkdir(parents=True,exist_ok=True)
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):return dict(path=str(p),sha256=sha(p),bytes=Path(p).stat().st_size)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);m=(now-START).total_seconds()/60
 x=dict(stage=stage,utc=now.isoformat(),awake_minutes=m,conservative_machine_minutes=m,workers=1,**kw)
 with (R/'CLOCK1041.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert m<(200 if stage.startswith('closeout') else 180),'machine budget';return x
def safe(p):
 return not any(x in str(p).lower() for x in ('jl964','joint_long_964','longjob','long_job','/scratch/','/raw/','/truth/','/answers/'))
def locate(p):
 p=Path(p)
 if p.exists():return p
 s=str(p); marker='/results/' if '/results/'in s else '/scripts/'
 rel=marker.strip('/')+'/'+s.split(marker,1)[1] if marker in s else s
 for base in [ROOT,*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]]:
  q=base/rel
  if q.exists():return q
 raise FileNotFoundError(p)
def default(ct,cr,a=30,cap=300):return dict(n=83,a=a,base=a,cap=cap,limit=1,mode=0,fault=0,skip=-1,dom=[list(range(a))for _ in range(4)],q=[-1]*83,ct=ct,cr=cr)
def encode(p):
 z=[p['n'],p['a'],len(p['ct']),p['base'],p['cap'],p['limit'],p['mode'],p.get('fault',0),p.get('skip',-1)]
 for d in p['dom']:z.extend([len(d),*d])
 z+=p['q']
 for c,k in zip(p['ct'],p['cr']):z.extend([len(c),len(k),*c,*k])
 return ' '.join(map(str,z))+'\n'
def parse(p):
 t=iter(Path(p).read_text().split());n,a,b,base=[int(next(t))for _ in range(4)];cap=float(next(t));limit,mode,fault,skip=[int(next(t))for _ in range(4)]
 dom=[[int(next(t))for _ in range(int(next(t)))]for _ in range(4)];q=[int(next(t))for _ in range(n)];ct=[];cr=[]
 for _ in range(b):
  ll,kk=int(next(t)),int(next(t));ct.append([int(next(t))for _ in range(ll)]);cr.append([int(next(t))for _ in range(kk)])
 assert not list(t);return dict(n=n,a=a,base=base,cap=cap,limit=limit,mode=mode,fault=fault,skip=skip,dom=dom,q=q,ct=ct,cr=cr)
def call(name,p,engine='roots',arm=2,seed=1041300000,model=False):
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not op.exists(),name
 ip.write_text(encode(p));args=[str(G/engine),str(arm),str(G/f'models/A{p["a"]}_order5.bin')if model else'-',str(seed)]
 began=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run(args,stdin=fi,stdout=fo,check=True,timeout=p['cap']+30)
 rows=[json.loads(s)for s in op.read_text().splitlines()];summary=rows[-1]
 rec=dict(name=name,engine=engine,arm=arm,seed=seed,input=pin(ip),output=pin(op),summary=summary,wall_seconds=time.monotonic()-began)
 with (G/'CALLS1041.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
 return rows,rec
def census(name,p):
 rows,rec=call(name,dict(p,cap=60,limit=1000000));s=rec['summary']
 assert len(rows)==1 and s['status']=='ROOT_CENSUS' and s['words']==math.prod(map(len,p['dom'])) and s['hits']==s['language_evaluations']==0
 return rec
def load_pure(path,names,extra=None):
 import ast
 tree=ast.parse(Path(path).read_text());ns=dict(extra or {})
 nodes=[x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name in names]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns);return ns
# Separate physical implementation, no task controller import or historical writes.
phys=load_pure(ROOT/'scripts/a30fn993_physical.py',{'physical_key','encrypt','decode'})
def encrypt(text,w,q,a=30):return phys['encrypt']('CL',w,q,text,a)
def decode(ct,w,q,a=30):return phys['decode']('CL',w,q,ct,a)
