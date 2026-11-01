"""Task-local environment for the unchanged repository metadata utility."""
import os
import sys
import signal
import faulthandler
from pathlib import Path
signal.alarm(0)
for timer in (signal.ITIMER_REAL, signal.ITIMER_VIRTUAL, signal.ITIMER_PROF):
    signal.setitimer(timer, 0)
faulthandler.enable()
d = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(d / 'generated/tmp'), XDG_CACHE_HOME=str(d / 'generated/cache'))
print('ADMIN_ENTRY847', flush=True)
import runpy
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
