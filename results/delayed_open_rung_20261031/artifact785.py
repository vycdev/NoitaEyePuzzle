print('785_ARTIFACT_BUDGET_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,os,runpy,io,contextlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common785 import *
# Apply the owner's per-command settings also to Git subprocesses inside the
# unedited metadata-only checker, without changing persistent Git settings.
pairs=[('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')];os.environ['GIT_CONFIG_COUNT']=str(len(pairs))
for i,(key,value) in enumerate(pairs):os.environ[f'GIT_CONFIG_KEY_{i}']=key;os.environ[f'GIT_CONFIG_VALUE_{i}']=value
buf=io.StringIO();sys.argv=['scripts/check_artifact_budget.py'];code=0
with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
 try:runpy.run_path('scripts/check_artifact_budget.py',run_name='__main__')
 except SystemExit as e:code=e.code or 0
(D/'ARTIFACT_BUDGET.txt').write_text(buf.getvalue());print(buf.getvalue(),end='',flush=True);raise SystemExit(code)
