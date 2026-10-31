print('778_KEYEXEC_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,pathlib,signal
signal.setitimer(signal.ITIMER_REAL,0)
os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(pathlib.Path(__file__).with_name('keys778.cjs')),*sys.argv[1:]])
