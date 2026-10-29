"""Serial regeneration; run only with this task's generated/ initially empty."""
import os,subprocess,sys,time,datetime,json
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parents[1];G=O/'generated'
assert not G.exists() or not any(G.iterdir()),'Preserve retained outputs: use a fresh checkout with task generated/ absent.'
G.mkdir(exist_ok=True)
sys.dont_write_bytecode=True
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[v]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1';os.environ['TMPDIR']=str(G);os.environ['XDG_CACHE_HOME']=str(G/'cache')
try:os.nice(10);priority='nice+10'
except PermissionError:priority='inherited; own-process nice+10 denied by sandbox'
now=datetime.datetime.now(datetime.timezone.utc).isoformat();(O/'START.json').write_text(json.dumps(dict(utc=now,monotonic_reference=time.monotonic(),monotonic_reference_utc=now,budget_seconds=12600,namespace=241000000,one_worker=True,priority=priority),indent=2)+'\n')
def py(file,*args):subprocess.run([sys.executable,str(O/file),*args],cwd=R,check=True)
def node(mode):subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker241.cjs'),mode],cwd=R,check=True)
py('prepare241.py');node('prepare');py('validate241.py','sources');node('instrument');py('validate241.py','historical');py('validate241.py','instrument');py('fit241.py','rehearse');node('pilot');py('validate241.py','pilot');py('rehearse_delivery241.py');py('preflight241.py');py('freeze241.py');node('production');py('validate241.py','production');py('fit241.py','fit');node('replay');py('audit241.py');py('deliver241.py','seal');py('deliver241.py','report')
