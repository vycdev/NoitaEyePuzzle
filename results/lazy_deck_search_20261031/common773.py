"""Task-local IO and synthetic-only pinned model, no equation solver imports."""
import os,sys,time,json,hashlib,datetime,importlib.util,types,math
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
OLD=REPO/'results/low_density_discovery_20261031'
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'),EDIT_NAMESPACE='773000000')
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[v]='1'
def save(name,obj):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);t=ROOT/'generated/tmp'/('atomic_'+p.name);t.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n');t.replace(p)
def read(name):return json.loads((ROOT/name).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clock(stage):
 s=read('START.json');e=time.time()-s['epoch'];r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=e,remaining=12600-e,cpu=time.process_time())
 with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 print('CLOCK',stage,round(e,3),flush=True)
 assert e<12600;return r
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def packet(tag):return json.loads((OLD/f'generated/solver/packet{tag}.input.json').read_text())
def canon(seq):
 names={};return [names.setdefault(x,len(names)) for x in seq]
def flatten(text):return [x for row in text for x in row]
def split(flat,lens):
 out=[];at=0
 for n in lens:out.append(list(flat[at:at+n]));at+=n
 assert at==len(flat);return out
