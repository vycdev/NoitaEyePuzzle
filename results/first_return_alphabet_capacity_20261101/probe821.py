exec("import signal,faulthandler; signal.alarm(0); faulthandler.enable(); print('ENTRY821 probe',flush=True)")
import time
def stop(sig,frame):
    print('COLLECT821 interruption received',flush=True);raise SystemExit(23)
signal.signal(signal.SIGTERM,stop)
print('READY821',flush=True)
time.sleep(30)
