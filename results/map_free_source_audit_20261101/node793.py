print('793_NODE_EXEC_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *
import signal
signal.setitimer(signal.ITIMER_REAL,0)
os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(G/'source_core793.cjs'),str(G/'source_jobs.json'),str(G/'rejected_sources.jsonl')])
