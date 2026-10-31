print('782_ARTIFACT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import subprocess,runpy,sys,pathlib
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1]
# Per-command Git config is injected into the unedited required checker.
_original=subprocess.check_output
def configured(cmd,*a,**kw):
 if isinstance(cmd,list)and cmd and cmd[0]=='git':cmd=['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*cmd[1:]]
 return _original(cmd,*a,**kw)
subprocess.check_output=configured
runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
