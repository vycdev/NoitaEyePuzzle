print('774_BUDGET_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
import runpy
config={'pack.threads':'1','index.threads':'1','maintenance.auto':'false','gc.auto':'0'};os.environ['GIT_CONFIG_COUNT']=str(len(config))
for i,(k,v) in enumerate(config.items()):os.environ[f'GIT_CONFIG_KEY_{i}']=k;os.environ[f'GIT_CONFIG_VALUE_{i}']=v
sys.argv=['scripts/check_artifact_budget.py'];runpy.run_path(str(REPO/'scripts/check_artifact_budget.py'),run_name='__main__')
