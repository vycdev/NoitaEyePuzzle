"""Task-local entry, reached through the unchanged absolute 754 bootstrap."""
import os, sys, signal, faulthandler, runpy
from pathlib import Path
D = Path(__file__).resolve().parent
os.write(2, b'STEP819_ENTRY\n')
faulthandler.enable()
signal.alarm(0)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(D/'generated/tmp'), TMP=str(D/'generated/tmp'), TEMP=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'), PYTHONPYCACHEPREFIX=str(D/'generated/cache'), UV_THREADPOOL_SIZE='1')
sys.path.insert(0, str(D))
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
