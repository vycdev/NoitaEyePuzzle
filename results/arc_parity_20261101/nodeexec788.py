print('788_NODEEXEC_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,signal,json
from pathlib import Path
D=Path(__file__).resolve().parent;target=str(Path(sys.argv[1]).resolve())
signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
os.environ['NOITA_DATA_ROOT']=str(D.parents[1])
code="process.stderr.write('788_NODE_HELPER_ENTRY\\n');process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\\n');process.exit(1)});const heartbeat788=()=>{const c=process.cpuUsage();if(process.env.HEARTBEAT_PATH)require('fs').writeFileSync(process.env.HEARTBEAT_PATH,String((c.user+c.system)/1e6));};heartbeat788();setInterval(heartbeat788,5000).unref();process.argv.splice(1,0,"+json.dumps(target)+");require("+json.dumps(target)+");"
os.execvp('node',['node','--single-threaded','--v8-pool-size=1','--report-on-fatalerror','--report-directory='+str(D/'generated/tmp'),'-e',code,*sys.argv[2:]])
