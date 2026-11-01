print('795_NODE_WRAPPER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,signal,pathlib
D=pathlib.Path(__file__).resolve().parent
signal.setitimer(signal.ITIMER_PROF,0);signal.setitimer(signal.ITIMER_REAL,0);signal.alarm(0)
signal.signal(signal.SIGPROF,signal.SIG_DFL);signal.signal(signal.SIGALRM,signal.SIG_DFL)
os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(D/'node_auth795.cjs')])
