# Launch with the owner's absolute Python and -I -S -B.
import sys,os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
D=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),UV_THREADPOOL_SIZE='1',NOITA_DATA_ROOT=str(D.parents[1]/'results/sticky_class_dose_20261030/generated/public'),EDIT_NAMESPACE='754000000')
sys.path[:0]=[str(D),'/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages',str(D.parents[1]/'results/flat_arm_redteam_20261030')]
import runpy
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')
