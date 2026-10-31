print('782_KEYEXEC_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,signal
signal.alarm(0);faulthandler.cancel_dump_traceback_later()
D=pathlib.Path(__file__).resolve().parent
os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(D/'keys782.cjs'),*sys.argv[1:]])
