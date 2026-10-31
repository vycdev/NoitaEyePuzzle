print('776_BUDGET_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,runpy,datetime
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from common776 import END,canon
now=datetime.datetime.now(datetime.timezone.utc);print(canon(dict(stage='artifact_budget_before',utc=now.isoformat())),flush=True);assert now.timestamp()<END
# Per-command config applies to every Git invocation inside the unchanged checker.
for i,(k,v)in enumerate([('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')]):os.environ['GIT_CONFIG_KEY_'+str(i)]=k;os.environ['GIT_CONFIG_VALUE_'+str(i)]=v
os.environ['GIT_CONFIG_COUNT']='4';sys.argv=['scripts/check_artifact_budget.py'];runpy.run_path(sys.argv[0],run_name='__main__')
