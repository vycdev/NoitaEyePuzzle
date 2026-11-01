print('803_BUDGET_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,runpy
from pathlib import Path
D=Path(__file__).resolve().parent
for k in ('TMPDIR','TMP','TEMP'):os.environ[k]=str(D/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(D/'generated/cache')
runpy.run_path('scripts/check_artifact_budget.py',run_name='__main__')
