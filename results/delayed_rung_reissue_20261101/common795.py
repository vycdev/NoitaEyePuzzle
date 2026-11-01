"""Task795 utilities: no historical main, write, clock or answer access."""
import os,sys,json,time,hashlib,datetime,importlib.util,types,itertools,math,random
from pathlib import Path
D=Path(__file__).resolve().parent;REPO=D.parents[1];G=D/'generated'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='795000000',UV_THREADPOOL_SIZE='1')
def save(name,x):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True);t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');t.replace(p)
def read(name):return json.loads((D/name).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def objsha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def clock(stage):
 start=datetime.datetime.fromisoformat(read('START.json')['utc'].replace('Z','+00:00'));now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-start).total_seconds();r=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,remaining=10800-elapsed,own_cpu=time.process_time())
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 print('795_CLOCK',stage,round(elapsed,3),flush=True);assert elapsed<10800;return r
def canon(seq):
 names={};return [names.setdefault(x,len(names)) for x in seq]
def flatten(rows):return [x for row in rows for x in row]
def split(flat,lens):
 out=[];at=0
 for n in lens:out.append(list(flat[at:at+n]));at+=n
 assert at==len(flat);return out
def tree(text):return [next((t for t,(a,b) in enumerate(zip(text[i],text[j])) if a!=b),min(len(text[i]),len(text[j]))) for i in range(len(text)) for j in range(i+1,len(text))]
_prob=None
def probability(p,text):
 global _prob
 if _prob is None:
  shim=types.ModuleType('common');shim.load=lambda path,name:types.SimpleNamespace(tree=tree);sys.modules['common']=shim
  load('source_bounds',D/'source_bounds.py');_prob=load('sourceprob795',D/'source_probability.py').probability
 return _prob(p,text)
def params(law):
 m=load('source795_params',D/'source_model795.py');p=m.params(11,4);p.update(law=law,k=2,d=3,cell=law+'4');return p
def packet(tag):return read(f'generated/solver/packet{tag}.input.json')
