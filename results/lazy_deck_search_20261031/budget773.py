print('773_ARTIFACT_BUDGET_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
import runpy,io,contextlib
for i,(k,v) in enumerate([('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')]):os.environ['GIT_CONFIG_KEY_'+str(i)]=k;os.environ['GIT_CONFIG_VALUE_'+str(i)]=v
os.environ['GIT_CONFIG_COUNT']='4'
clock('artifact_budget_before')
f=io.StringIO()
with contextlib.redirect_stdout(f):
 ns=runpy.run_path(str(REPO/'scripts/check_artifact_budget.py'),run_name='artifact_budget773');rc=ns['main']()
print(f.getvalue(),end='',flush=True);save('ARTIFACT_BUDGET.json',dict(returncode=rc,output=f.getvalue(),per_command_git_config=True));assert rc==0
clock('artifact_budget_checkpoint')
