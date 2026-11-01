print('FIRST_STATEMENT_818',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,signal,runpy,resource
from pathlib import Path
signal.alarm(0); signal.signal(signal.SIGALRM,signal.SIG_IGN)
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key]='1'
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONDONTWRITEBYTECODE='1')
if 'CPU_LIMIT_818' in os.environ:
    cap=int(os.environ['CPU_LIMIT_818']); resource.setrlimit(resource.RLIMIT_CPU,(cap,cap+1))
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')
