print('786_OUTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib
D=pathlib.Path(__file__).resolve().parent
os.execv(str(D/'generated/watch786'),['watch786',*sys.argv[1:]])
