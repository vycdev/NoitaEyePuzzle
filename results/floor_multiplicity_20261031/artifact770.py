print('770_ARTIFACT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,pathlib,runpy
D=pathlib.Path(__file__).resolve().parent
for i,(key,value) in enumerate([('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')]):
 os.environ['GIT_CONFIG_KEY_'+str(i)]=key;os.environ['GIT_CONFIG_VALUE_'+str(i)]=value
os.environ['GIT_CONFIG_COUNT']='4'
sys.argv=[str(D.parents[1]/'scripts/check_artifact_budget.py')]
runpy.run_path(sys.argv[0],run_name='__main__')
