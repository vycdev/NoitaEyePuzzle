import sys; print('811_CHILD_ENTRY', flush=True); import faulthandler; faulthandler.enable()
import signal
signal.alarm(0); signal.setitimer(signal.ITIMER_REAL,0)
received=[]
signal.signal(signal.SIGINT,lambda s,f:received.append(s))
print('811_READY',flush=True)
signal.pause()
assert received==[signal.SIGINT]
print('811_INTERRUPT_COLLECTABLE',flush=True)
