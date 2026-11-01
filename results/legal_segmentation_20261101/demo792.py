print('792_DEMO_ENTRY',flush=True)
import faulthandler; faulthandler.enable()
import signal,time,sys
signal.signal(signal.SIGTERM,lambda s,f:sys.exit(0))
time.sleep(20)
