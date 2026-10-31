import sys,pathlib,runpy,subprocess
R=pathlib.Path(__file__).resolve().parents[2];raw=subprocess.check_output
FLAGS=['-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0']
def limited(args,*a,**k):
 if isinstance(args,list)and args and args[0]=='git':args=['git',*FLAGS,*args[1:]]
 return raw(args,*a,**k)
subprocess.check_output=limited
sys.argv=[str(R/'scripts/check_artifact_budget.py')];runpy.run_path(sys.argv[0],run_name='__main__')
