"""Regenerate in a clean owned output directory; never overwrite receipts."""
import os,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parents[1]
if (O/'protocol.json').exists():raise SystemExit('Preserve historical receipts: use a clean checkout/output snapshot with generated/ absent and START/current clock deliberately reset before a new authorized replication.')
e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(O/'generated/tmp'),XDG_CACHE_HOME=str(O/'generated/cache'),NOITA_DATA_ROOT=str(R))
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:e[k]='1'
try:os.nice(5)
except OSError:pass
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'tiny.cjs'),str(O/'TINY.json')],env=e,cwd=R,check=True)
for script,args in [('prepare.py',[]),('rehearse_controller.py',[]),('freeze.py',[]),('run.py',['pilot']),('run.py',['capability']),('run.py',['main']),('run.py',['validate']),('run.py',['finalize'])]:subprocess.run([sys.executable,str(O/script),*args],env=e,cwd=R,check=True)
