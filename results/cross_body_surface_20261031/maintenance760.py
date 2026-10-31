print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib,os,runpy,json,datetime
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1]
# Per-command environment config inherited by every Git subprocess of the unchanged check.
for i,(k,v)in enumerate([('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')]):os.environ['GIT_CONFIG_KEY_'+str(i)]=k;os.environ['GIT_CONFIG_VALUE_'+str(i)]=v
os.environ['GIT_CONFIG_COUNT']='4'
script=sys.argv[1];assert script in ('scripts/check_artifact_budget.py','scripts/build_research_map.py')
sys.argv=[str(ROOT/script)];runpy.run_path(str(ROOT/script),run_name='__main__')
