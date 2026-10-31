print('775_KEYEXEC_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,pathlib
os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(pathlib.Path(__file__).with_name('keys775.cjs')),*sys.argv[1:]])
