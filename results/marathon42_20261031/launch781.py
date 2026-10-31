print('781_OUTER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
import subprocess
stage=sys.argv[1]
log=(G/(stage+'_worker1.log')).open('ab',buffering=0)
p=subprocess.Popen([str(G/'watch781'),stage+'_worker1','0',str(D/'worker781.py'),stage,'1'],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT);p.stdin.close()
try:
 from worker781 import dispatch
 dispatch(stage,0)
 rc=p.wait();assert rc==0,('worker1_exit',rc)
finally:
 # Await the finite owned worker even if slot0 raises; killing only its native
 # supervisor could leave its numerical child alive during a subsequent stage.
 if p.poll() is None:p.wait()
 log.close()
print('781_BOTH_WORKERS_EXIT',flush=True)
