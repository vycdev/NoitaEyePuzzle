print('787_GENERIC_NODEEXEC_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,signal,json
from pathlib import Path
D=Path(__file__).resolve().parent;target=str(Path(sys.argv[1]).resolve());signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
code="process.stderr.write('787_NODE_HELPER_ENTRY\\n');process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\\n');process.exit(1)});require("+json.dumps(target)+");"
os.execvp('node',['node','--single-threaded','--v8-pool-size=1','--report-on-fatalerror','--report-directory='+str(D/'generated/tmp'),'-e',code,*sys.argv[2:]])
