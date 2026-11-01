"""Absolute boot754 entry, one worker; own inherited timers disabled."""
import sys,os,signal,faulthandler
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
faulthandler.enable()
if sys.argv[1]=='probe':
    print('owned-interruption-ready',flush=True)
    signal.pause()
elif sys.argv[1]=='worker':
    from run854 import execute
    execute(sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5])
elif sys.argv[1]=='controller':
    from control854 import dispatch
    dispatch(sys.argv[2])
else: raise SystemExit('unknown entry mode')
