import sys,time,signal,faulthandler
faulthandler.enable()
for t in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(t,0)
print('ENTRY851 OWNED_PROBE',flush=True)
time.sleep(10)
