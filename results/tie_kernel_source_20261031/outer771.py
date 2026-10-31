print('771_OUTER_LAUNCH_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib
P=pathlib.Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(P/'generated/tmp'),XDG_CACHE_HOME=str(P/'generated/cache'))
watch=str(P/'generated/watch771')
os.execv(watch,[watch,*sys.argv[1:]])
