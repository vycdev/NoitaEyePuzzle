print('767_FINISH_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
def rebuild():
 from rebuild767 import run
 run()
def report():
 from deliver767 import run
 run()
def replay():
 from reproduce767 import run
 run()
def reference():
 from reference767 import run
 run()
def budget(final=False):
 import os,runpy,contextlib,io,json
 from common767 import P,G,save,clock
 clock('artifact_budget_before',delivery=True)
 for k,(key,value)in enumerate([('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')]):os.environ['GIT_CONFIG_KEY_'+str(k)]=key;os.environ['GIT_CONFIG_VALUE_'+str(k)]=value
 os.environ['GIT_CONFIG_COUNT']='4';sys.argv=['scripts/check_artifact_budget.py'];buf=io.StringIO();code=0
 try:
  with contextlib.redirect_stdout(buf):runpy.run_path(sys.argv[0],run_name='__main__')
 except SystemExit as e:code=e.code or 0
 print(buf.getvalue(),flush=True);save('artifact_budget_final.json'if final else'ARTIFACT_BUDGET.json',dict(status='PASS'if code==0 else'FAIL',exit=code,output=buf.getvalue(),scope='staged changes; per-Git invocation environment pins threads1 and automatic maintenance off; script Git metadata reads use pipes',clock=clock('artifact_budget_checkpoint',delivery=True)),G if final else P);assert code==0
def budget_final():budget(True)
def package():
 from package767 import run
 run()
if __name__=='__main__':globals()[sys.argv[1]]()
