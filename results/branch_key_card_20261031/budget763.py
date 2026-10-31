print('BUDGET763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,subprocess,runpy
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1]
old=subprocess.check_output
flags=['-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0']
def configured(args,*a,**kw):return old([args[0],*flags,*args[1:]]if isinstance(args,list)and args and args[0]=='git'else args,*a,**kw)
subprocess.check_output=configured
sys.argv=[str(ROOT/'scripts/check_artifact_budget.py')]
runpy.run_path(sys.argv[0],run_name='__main__')
