print('780_ARTIFACT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,subprocess,runpy,ast,json,time
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';FLAGS=['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0']
for p in D.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
original=subprocess.check_output
def checked(cmd,*a,**kw):
 if isinstance(cmd,(list,tuple))and cmd[0]=='git':cmd=FLAGS+list(cmd[1:])
 return original(cmd,*a,**kw)
subprocess.check_output=checked
sys.argv=[str(ROOT/'scripts/check_artifact_budget.py')]
runpy.run_path(sys.argv[0],run_name='__main__')
