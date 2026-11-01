"""Newly owned interruption handle only; no scientific work."""
import signal,faulthandler
faulthandler.enable()
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
print('ENTRY owned probe',flush=True)
signal.pause()
