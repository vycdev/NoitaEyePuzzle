import signal,faulthandler,time
signal.alarm(0);faulthandler.enable()
def stop(sig,frame):
    print('COLLECT813 interruption received',flush=True)
    raise SystemExit(23)
signal.signal(signal.SIGINT,stop)
print('ENTRY813 probe READY813',flush=True)
time.sleep(30)
