print('790_ARTIFACT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common790 import *
import runpy
record='--verify-only'not in sys.argv
if record:clock('artifact_budget_before',delivery=True)
sys.argv=[str(ROOT/'scripts/check_artifact_budget.py')]
try:runpy.run_path(sys.argv[0],run_name='__main__')
except SystemExit as e:
 if record:save('ARTIFACT_BUDGET.json',dict(passed=e.code==0,exit_code=e.code,scope='Required staged metadata-only artifact check; no research inputs opened.'))
 raise
