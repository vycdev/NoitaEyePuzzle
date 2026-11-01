print('798_BUDGET_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base798 import *
import subprocess
for i,(key,value) in enumerate([('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')]):
 os.environ['GIT_CONFIG_KEY_'+str(i)]=key;os.environ['GIT_CONFIG_VALUE_'+str(i)]=value
os.environ['GIT_CONFIG_COUNT']='4'
import runpy,contextlib,io
buf=io.StringIO()
try:
 with contextlib.redirect_stdout(buf):runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
except SystemExit as e:
 code=e.code or 0
else:code=0
print(buf.getvalue(),end='',flush=True)
save('ARTIFACT_BUDGET.json',dict(exit_code=code,output=buf.getvalue(),metadata_only=True))
raise SystemExit(code)
