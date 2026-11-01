print('785_NODE_LAUNCH_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,signal
signal.setitimer(signal.ITIMER_REAL,0);signal.setitimer(signal.ITIMER_PROF,0)
os.execvp('node',['node','--single-threaded','--v8-pool-size=1','results/delayed_open_rung_20261031/auth785.cjs'])
