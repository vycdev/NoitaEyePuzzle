print('766_CHECKS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
from base766 import *
import runpy,io,contextlib

def run(which):
 clock('delivery_'+which+'_start',delivery=True)
 os.environ.update(GIT_CONFIG_COUNT='4',GIT_CONFIG_KEY_0='pack.threads',GIT_CONFIG_VALUE_0='1',GIT_CONFIG_KEY_1='index.threads',GIT_CONFIG_VALUE_1='1',GIT_CONFIG_KEY_2='maintenance.auto',GIT_CONFIG_VALUE_2='false',GIT_CONFIG_KEY_3='gc.auto',GIT_CONFIG_VALUE_3='0')
 sys.argv=['helper766'];module=runpy.run_path(str(ROOT/'scripts'/('build_research_map.py'if which=='map'else'check_artifact_budget.py')),run_name='helper766');out=io.StringIO()
 with contextlib.redirect_stdout(out):rc=module['main']()
 print(out.getvalue(),flush=True);assert rc in[0,None];save('CHECK_'+which.upper()+'.json',dict(exit=rc,output=out.getvalue(),clock=clock('delivery_'+which+'_complete',delivery=True)))
