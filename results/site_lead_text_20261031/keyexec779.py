print('779_KEYEXEC_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib
D=pathlib.Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(D/'keys779.cjs'),*sys.argv[1:]])
