print('765_BUDGET_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,runpy
from pathlib import Path
D=Path(__file__).resolve().parent;repo=D.parents[1]
os.environ['PATH']=str(D/'generated/bin')+os.pathsep+os.environ['PATH']
os.environ['TMPDIR']=str(D/'generated/tmp');os.environ['XDG_CACHE_HOME']=str(D/'generated/cache')
sys.argv=[str(repo/'scripts/check_artifact_budget.py')]
runpy.run_path(sys.argv[0],run_name='__main__')
