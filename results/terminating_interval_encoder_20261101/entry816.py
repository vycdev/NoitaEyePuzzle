"""Run only through unchanged boot754; make runtime settings task-local first."""
import os, sys, signal, faulthandler, runpy
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL, 0)
faulthandler.enable()
print('ENTRY816', os.getpid(), flush=True)
from pathlib import Path
root = Path(__file__).resolve().parent
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
            'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key]='1'
os.environ.update(TMPDIR=str(root/'generated/tmp'),
                  XDG_CACHE_HOME=str(root/'generated/cache'),
                  PYTHONPYCACHEPREFIX=str(root/'generated/cache'),
                  UV_THREADPOOL_SIZE='1')
sys.path.insert(0,str(root))
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')
