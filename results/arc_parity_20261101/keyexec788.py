print('788_KEYEXEC_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,signal
from pathlib import Path
D=Path(__file__).resolve().parent
signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),UV_THREADPOOL_SIZE='1',NOITA_DATA_ROOT=str(D.parents[1]))
os.execvp('node',['node','--single-threaded','--v8-pool-size=1','--report-on-fatalerror','--report-directory='+str(D/'generated/tmp'),str(D/'keys788.cjs'),*sys.argv[1:]])
