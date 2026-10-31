print('782_OUTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib
D=pathlib.Path(__file__).resolve().parent
os.execv(str(D/'generated/watch782'),['watch782',*sys.argv[1:]])
