import signal,faulthandler,time,sys
from pathlib import Path
signal.alarm(0);faulthandler.enable();print('ENTRY812 probe',flush=True)
D=Path(__file__).resolve().parent
def stop(sig,frame):
    (D/'generated/interrupt_collected').write_text('own child received SIGINT\n')
    raise SystemExit(23)
signal.signal(signal.SIGINT,stop)
(D/'generated/interrupt_ready').write_text('ready\n')
time.sleep(30)
