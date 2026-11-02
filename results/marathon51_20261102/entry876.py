"""Absolute-Python isolated entry; boot754 can also launch this entry unchanged."""
import sys,os,runpy
from pathlib import Path
D=Path(__file__).resolve().parent
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONDONTWRITEBYTECODE='1')
sys.path[:0]=[str(D),'/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages']
sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')
