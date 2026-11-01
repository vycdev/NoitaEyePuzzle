print('798_NODE_ENTRY',flush=True);import faulthandler;faulthandler.enable()
from base798 import *
import signal
signal.setitimer(signal.ITIMER_REAL,0)
os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(G/'source_core798.cjs'),sys.argv[1],sys.argv[2]])
