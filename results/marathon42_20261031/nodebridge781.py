print('781_NODE_BRIDGE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,signal,pathlib
signal.setitimer(signal.ITIMER_REAL,0)
D=pathlib.Path(__file__).resolve().parent
os.environ.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle-lane3/results/sticky_class_dose_20261030/generated/public',EDIT_NAMESPACE='781000000',TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),UV_THREADPOOL_SIZE='1',HEARTBEAT_PATH=str(D/'generated'/str(sys.argv[1]+'.cpu')))
os.execvp('node',['node','--single-threaded','--v8-pool-size=1',*sys.argv[2:]])
