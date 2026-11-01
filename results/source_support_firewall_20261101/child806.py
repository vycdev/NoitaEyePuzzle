import faulthandler
faulthandler.enable()
import sys,time,signal,resource
mode=sys.argv[1]
if mode=='stall':
    time.sleep(1000)
else:
    print('ENTRY step806 child '+mode,flush=True)
    if mode=='clean':sys.exit(0)
    if mode=='nonzero':sys.exit(7)
    def interrupted(sig,frame):
        print('COLLECTABLE_SIGNAL '+str(sig),flush=True)
        sys.exit(128+sig)
    signal.signal(signal.SIGINT,interrupted);signal.signal(signal.SIGTERM,interrupted)
    time.sleep(1000)
