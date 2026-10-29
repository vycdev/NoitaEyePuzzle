"""Request lower priority on this own worker, then replace process with stage."""
import os,sys,json,datetime
from pathlib import Path
O=Path(__file__).resolve().parent
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[v]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1';os.environ['TMPDIR']=str(O/'generated');os.environ['XDG_CACHE_HOME']=str(O/'generated/cache')
try:os.nice(10);priority='own worker nice+10'
except PermissionError:priority='own-worker request denied; inherited priority'
with (O/'PRIORITY.jsonl').open('a') as f:f.write(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),stage=sys.argv[1:],priority=priority))+'\n')
if sys.argv[1]=='node':args=['node','--single-threaded','--v8-pool-size=1',str(O/'worker241.cjs'),*sys.argv[2:]]
else:args=[sys.executable,str(O/sys.argv[1]),*sys.argv[2:]]
os.execvp(args[0],args)
