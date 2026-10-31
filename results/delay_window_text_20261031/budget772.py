print('772_FINAL_BUDGET_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import gate772,runpy
original=subprocess.check_output
def check_output(cmd,*args,**kw):return gate772.git(cmd[1:]).encode()if cmd and cmd[0]=='git'else original(cmd,*args,**kw)
subprocess.check_output=check_output
code=runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='budget772_module')['main']()
print(canon(dict(event='772_BUDGET_DONE',own_cpu_seconds=time.process_time(),exit=code)),flush=True)
raise SystemExit(code)
