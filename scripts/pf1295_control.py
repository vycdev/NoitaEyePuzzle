"""One timed and reaped PHASEFIT child, never more than two task processes."""
import os,sys,subprocess,datetime as dt
from pathlib import Path
root=Path(__file__).resolve().parents[1]
start=dt.datetime.fromisoformat('2026-11-11T02:15:46+00:00')
remain=10800-(dt.datetime.now(dt.timezone.utc)-start).total_seconds()-90
assert remain>0
env=os.environ.copy()
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    env[k]='1'
env.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(root/'generated/pf1295/tmp'),XDG_CACHE_HOME=str(root/'generated/pf1295/cache'))
script='pf1295_stage0.py' if sys.argv[1]=='stage0' else 'pf1295_experiment.py'
args=[] if script=='pf1295_stage0.py' else sys.argv[1:]
with subprocess.Popen([sys.executable,str(root/'scripts'/script),*args],cwd=root,env=env) as child:
    try:code=child.wait(timeout=remain)
    except BaseException:
        child.kill();child.wait();raise
sys.exit(code)
