import sys; print('STEP808_INTERRUPT_STARTED', flush=True); import faulthandler; faulthandler.enable()
import signal
from pathlib import Path
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL, 0)
def stop(sig, frame):
    print('OWN_CHILD_INTERRUPT_COLLECTABLE', flush=True)
    raise SystemExit(0)
signal.signal(signal.SIGINT, stop)
Path(__file__).resolve().parent.joinpath('generated/interrupt.ready').write_text('ready\n')
signal.pause()
