"""Task-owned synthetic input-only utilities; never imports the plant generator."""
import os,sys,json,time,hashlib,datetime,importlib.util,types,itertools,math
from pathlib import Path
D=Path(__file__).resolve().parent
REPO=D.parents[1]
OLD=REPO/'results/low_density_discovery_20261031'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),EDIT_NAMESPACE='774000000')
def save(name,x):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True);tmp=D/'generated/tmp'/('atomic_'+p.name);tmp.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');tmp.replace(p)
def read(name):return json.loads((D/name).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def objsha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def clock(stage):
 s=read('START.json');elapsed=time.time()-s['epoch'];r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed,remaining=14400-elapsed,own_cpu=time.process_time())
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 print('CLOCK',stage,round(elapsed,2),flush=True);assert elapsed<14400;return r
def canon(seq):
 names={};return [names.setdefault(x,len(names)) for x in seq]
def flatten(rows):return [x for row in rows for x in row]
def split(flat,lens):
 out=[];at=0
 for n in lens:out.append(list(flat[at:at+n]));at+=n
 assert at==len(flat);return out
def tree(text):return [next((t for t,(a,b) in enumerate(zip(text[i],text[j])) if a!=b),min(len(text[i]),len(text[j]))) for i in range(9) for j in range(i+1,9)]
def shape(packet):
 from collections import Counter
 p=packet['params'];counts=Counter(flatten(packet['ciphertext']));L=sum(counts.values());f=p['f']
 return dict(n=p['n'],a=p['a'],m=p['m'],f=f,length=L,labels=len(counts),largest_share=max(counts.values())/L,smallest_observed_share=min(counts.values())/L,smallest_all_share=min([counts[i] for i in range(p['n'])])/L,shape='CLOSED' if len(counts)<=f else 'OPEN')
def packet(tag):
 p=D/f'generated/solver/packet{tag}.input.json'
 if not p.exists():p=OLD/f'generated/solver/packet{tag}.input.json'
 return json.loads(p.read_text())
_prob=None
def probability(p,text):
 global _prob
 if _prob is None:
  shim=types.ModuleType('common');shim.load=lambda path,name:types.SimpleNamespace(tree=tree);sys.modules['common']=shim
  load('source_bounds',OLD/'generated/code/source_bounds.py');_prob=load('prob774',OLD/'generated/code/source_probability.py').probability
 return _prob(p,text)
def physical_gather(key,text):
 out=[]
 for body in text:
  cards=key['deck'].copy();row=[]
  for j in body:
   row.append(cards[key['read'][j]]);cards=[cards[x] for x in key['actions'][j]]
  out.append(row)
 return out
def physical_positions(key,text):
 n=key['n'];invs=[]
 for u in key['actions']:
  inv=[0]*n
  for x,y in enumerate(u):inv[y]=x
  invs.append(inv)
 out=[]
 for body in text:
  pos=[key['deck'].index(c) for c in range(n)];row=[]
  for j in body:
   site=key['read'][j];row.append(next(c for c,x in enumerate(pos) if x==site));pos=[invs[j][x] for x in pos]
  out.append(row)
 return out
def legal(k,p):
 n=p['n'];a=p['a'];R=k['read'];sites=list(range(n))
 if len(R)!=a or len(set(R))!=a or sorted(k['deck'])!=sites or sorted(k['S'])!=sites:return False
 if len(k['F'])!=p['f'] or not set(R)<=set(k['F']):return False
 for j,(u,ps) in enumerate(zip(k['actions'],k['pairs'])):
  v=k['S'].copy()
  if len(ps)!=p['m']:return False
  for x,y in ps:
   if x==y:return False
   v[x],v[y]=v[y],v[x]
  if v!=u or R[j] in [u[r] for r in R]:return False
 return True
