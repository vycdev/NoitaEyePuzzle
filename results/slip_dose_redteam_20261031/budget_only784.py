print('784_BUDGET_ONLY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,runpy
from delivery784 import configure_git,ROOT
configure_git()
sys.argv=[str(ROOT/'scripts/check_artifact_budget.py')]
runpy.run_path(sys.argv[0],run_name='__main__')
