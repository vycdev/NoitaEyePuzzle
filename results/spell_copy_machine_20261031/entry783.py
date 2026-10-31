print('783_ENTRY', flush=True)
import faulthandler; faulthandler.enable()
import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import base783 as B
if sys.argv[1]=='keys':
    import os, signal
    signal.setitimer(signal.ITIMER_REAL,0)
    signal.signal(signal.SIGALRM,signal.SIG_DFL)
    os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(B.D/'keys783.cjs')])
elif sys.argv[1]=='budget':
    import os, runpy
    os.environ.update(GIT_CONFIG_COUNT='4',GIT_CONFIG_KEY_0='pack.threads',GIT_CONFIG_VALUE_0='1',GIT_CONFIG_KEY_1='index.threads',GIT_CONFIG_VALUE_1='1',GIT_CONFIG_KEY_2='maintenance.auto',GIT_CONFIG_VALUE_2='false',GIT_CONFIG_KEY_3='gc.auto',GIT_CONFIG_VALUE_3='0')
    runpy.run_path(str(B.ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
else:
    import study783
    getattr(study783,sys.argv[1])()
