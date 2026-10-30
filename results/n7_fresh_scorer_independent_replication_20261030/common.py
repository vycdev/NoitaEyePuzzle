import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[name]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import datetime,hashlib,json,time,sys,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
os.environ['TMPDIR']=str(ROOT/'generated/tmp')
sys.path.insert(0,str(ROOT/'dependencies'))
def save(name,value):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def clock(stage):
 start=json.loads((ROOT/'START.json').read_text()); elapsed=time.monotonic()-start['monotonic']
 row={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'awake_seconds':elapsed,'remaining_seconds':start['cap_seconds']-elapsed}
 with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 if elapsed>=start['cap_seconds']:raise RuntimeError('awake cap')
 return row
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def canon(seq):
 names={};return tuple(names.setdefault(x,len(names)) for x in seq)
def load(path,name):
 target=ROOT/'dependencies'/Path(path).name
 spec=importlib.util.spec_from_file_location(name,target);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def history():
 import posterior,types
 posterior.ROOT=ROOT
 def vector_scorer(p):
  previous=sys.modules['common'];shim=types.ModuleType('common');shim.load_old=lambda:posterior.old
  sys.modules['common']=shim
  try:
   spec=importlib.util.spec_from_file_location('owned_objective157',ROOT/'dependencies/objective.py')
   module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  finally:sys.modules['common']=previous
  return module.SourcePrior(p)
 posterior.vector_scorer=vector_scorer
 return posterior
