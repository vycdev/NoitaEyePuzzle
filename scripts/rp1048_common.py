"""Task-local card-return puzzle study. No import-time scientific input reads."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/root_prior_1048_20261105';G=R/'generated'
for d in ['tmp','cache','books','inputs','answers','scores','tables','outputs']:(G/d).mkdir(parents=True,exist_ok=True)
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import json,hashlib,datetime as dt,time,subprocess,random,itertools,re,math,ast,functools,collections
START=dt.datetime.fromisoformat('2026-11-05T03:04:36+00:00')
L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20]
ALPH={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):return dict(path=str(p),sha256=sha(p),bytes=Path(p).stat().st_size)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);m=(now-START).total_seconds()/60
 z=dict(stage=stage,utc=now.isoformat(),awake_minutes=m,machine_minutes=m,charge='all elapsed, serial numerical children, one thread')
 with (R/'CLOCK1048.jsonl').open('a')as f:f.write(json.dumps(z)+'\n')
 print(z,flush=True);assert m<(200 if stage.startswith('closeout') else 180)
 status=subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True).strip()
 with (G/'longjob_status.txt').open('a')as f:f.write(stage+' '+status+'\n')
 return z
def locate(p):
 p=Path(p)
 if p.exists():return p
 s=str(p);rel=s[s.index('/results/')+1:]if'/results/'in s else s
 for b in [ROOT.with_name('NoitaEyePuzzle'),*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]]:
  q=b/rel
  if q.is_file():return q
 raise FileNotFoundError(p)
def definitions(path,names,ns):
 tree=ast.parse(Path(path).read_text());nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def stats(ct):
 result=[]
 for cut in [False,True]:
  h=[0]*65;by=[]
  for b,row in enumerate(ct):
   last={};hh=[0]*65
   for t,y in enumerate(row):
    if cut and t<OPEN[b]:continue
    if y in last:hh[min(64,t-last[y]-1)]+=1
    last[y]=t
   by.append(hh);h=[x+y for x,y in zip(h,hh)]
  result.append(dict(hist=h,per_body=by))
 return dict(full=result[0],post_open=result[1])
def actions(a,w,model='CL'):
 ns=dict(itertools=itertools,functools=functools)
 if model=='CL':
  definitions(ROOT/'scripts/fcl1041_physical.py',{'readers','destinations'},ns);return ns['destinations'](83,a,w)
 definitions(ROOT/'scripts/hy1019_actions.py',{'readers','pull'},ns)
 return [[ns['pull']('M61_A4',tuple(w),z,a,83).index(p)for p in range(83)]for z in range(a)]
def encrypt(pt,w,q,a,model='CL'):
 dest=actions(a,w,model);rs=[3*x for x in range(a)]if a<=27 else[83*x//a for x in range(a)]
 out=[]
 for body in pt:
  deck=[0]*83
  for y,s in enumerate(q):deck[s]=y
  ct=[]
  for z in body:
   ct.append(deck[rs[z]]);nxt=[0]*83
   for s,y in enumerate(deck):nxt[dest[z][s]]=y
   deck=nxt
  out.append(ct)
 return out
def source_context():
 ns=dict(random=random,re=re,L=L,OPEN=OPEN,G=G,SOURCE_ALPH={'A27':ALPH[27],'A30':ALPH[30]},CACHE={})
 tree=ast.parse((ROOT/'scripts/hy1019_sourceplant.py').read_text())
 nodes=[n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in ['TREE','TOPO','GROUPS']for t in n.targets)]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'source1048','exec'),ns)
 definitions(ROOT/'scripts/hy1019_sourceplant.py',{'validate_framing','packet','provenance'},ns)
 return ns
def keyword(i,a,model='CL'):
 w=[]
 for _ in range(4 if model=='CL'else 2):w.append(i%a);i//=a
 return w[::-1]+([]if model=='CL'else[0,0])
