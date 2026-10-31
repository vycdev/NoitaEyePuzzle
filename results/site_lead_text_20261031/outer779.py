print('779_OUTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib
D=pathlib.Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
os.execv(str(D/'generated/watch779'),['watch779',*sys.argv[1:]])
