"""Run the unchanged staged artifact checker with constrained Git subprocesses."""
from common804 import *
import subprocess,runpy
original=subprocess.check_output
def limited(args,*a,**kw):
    if args and args[0]=='git':
        args=['git','-c','pack.threads=1','-c','index.threads=1',
              '-c','maintenance.auto=false','-c','gc.auto=0',*args[1:]]
    return original(args,*a,**kw)
subprocess.check_output=limited
now=datetime.datetime.now(datetime.timezone.utc)
assert (now-START).total_seconds()<10800,'HARD_TIME_LIMIT'
print('ARTIFACT_BUDGET_UTC '+now.isoformat(),flush=True)
runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
