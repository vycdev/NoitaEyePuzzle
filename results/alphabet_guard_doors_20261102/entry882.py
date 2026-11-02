import sys,os,runpy
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D),'/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages']
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONDONTWRITEBYTECODE='1')
sys.argv=sys.argv[1:];runpy.run_path(str(D/sys.argv[0]),run_name='__main__')
