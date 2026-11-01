print('786_NODEEXEC_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,signal
D=pathlib.Path(__file__).resolve().parent
signal.setitimer(signal.ITIMER_REAL,0);faulthandler.cancel_dump_traceback_later()
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),EDIT_NAMESPACE='786000000',NOITA_DATA_ROOT=str(D.parents[1]/'results/sticky_class_dose_20261030/generated/public'))
os.execvp('node',['node','--single-threaded','--v8-pool-size=1',str(D/'source786.cjs'),*sys.argv[1:]])
