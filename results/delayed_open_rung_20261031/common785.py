"""Step785 synthetic-only utilities. Historical bulk is read in place."""
import os,sys,json,time,hashlib,datetime,importlib.util,types,itertools,math,random
from pathlib import Path
D=Path(__file__).resolve().parent
REPO=D.parents[1]
OLD=REPO/'results/low_density_discovery_20261031'
FAIR=REPO/'results/fair_packet_redteam_20261031'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),EDIT_NAMESPACE='785000000')
def save(name,x):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');tmp.replace(p)
def read(name):return json.loads((D/name).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def objsha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def clock(stage):
 s=read('START.json');elapsed=time.time()-s['epoch'];r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed,remaining=14400-elapsed,own_cpu=time.process_time())
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 print('785_CLOCK',stage,round(elapsed,2),flush=True);assert elapsed<14400;return r
def canon(seq):
 names={};return [names.setdefault(x,len(names)) for x in seq]
def flatten(rows):return [x for row in rows for x in row]
def split(flat,lens):
 out=[];at=0
 for n in lens:out.append(list(flat[at:at+n]));at+=n
 assert at==len(flat);return out
def tree(text):return [next((t for t,(a,b) in enumerate(zip(text[i],text[j])) if a!=b),min(len(text[i]),len(text[j]))) for i in range(len(text)) for j in range(i+1,len(text))]
def shape(pk):
 from collections import Counter
 p=pk['params'];c=Counter(flatten(pk['ciphertext']));L=sum(c.values());n=p['n']
 return dict(n=n,a=p['a'],f=p['f'],length=L,labels=len(c),largest_share=max(c.values())/L,smallest_observed_share=min(c.values())/L,smallest_all_share=min(c[i] for i in range(n))/L,shape='CLOSED' if len(c)<=p['f'] else 'OPEN')
def packet(tag):return read(f'generated/solver/packet{tag}.input.json')
_prob=None
def probability(p,text):
 global _prob
 if _prob is None:
  shim=types.ModuleType('common');shim.load=lambda path,name:types.SimpleNamespace(tree=tree);sys.modules['common']=shim
  load('source_bounds',OLD/'generated/code/source_bounds.py');_prob=load('sourceprob785',OLD/'generated/code/source_probability.py').probability
 return _prob(p,text)
CELLS={'R3':('R',3,3,8),'R4':('R',4,3,8),'I4':('I',4,3,8),'I3':('I',3,3,4),'R4D0':('R',4,0,4)}
def pcell(cell):
 law,a,d,_=CELLS[cell];m=load('params785',OLD/'generated/code/model518.py');p=m.params(11,a);p.update(law=law,k=2,d=d,cell=cell);return p
