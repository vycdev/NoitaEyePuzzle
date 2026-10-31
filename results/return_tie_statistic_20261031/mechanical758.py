# All Python delivery helpers also use absolute Python through boot754.
import sys,pathlib,subprocess,runpy,os
D=pathlib.Path(__file__).resolve().parent;R=D.parents[1]
# The mandated budget script internally invokes git; inject per-command limits
# at its real subprocess boundary, without changing the historical script.
raw=subprocess.check_output
FLAGS=['-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0']
def limited(args,*a,**k):
 if isinstance(args,list)and args and args[0]=='git':args=['git',*FLAGS,*args[1:]]
 return raw(args,*a,**k)
subprocess.check_output=limited
sys.argv=[str(R/'scripts'/sys.argv[1])]
runpy.run_path(sys.argv[0],run_name='__main__')
