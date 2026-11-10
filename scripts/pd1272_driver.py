"""One timed, reaped single-thread child at a time; no detached puzzle jobs."""
from pd1272_common import *
import argparse
def call(args,timeout=180):
    clock('child_before',args=args)
    begin=time.monotonic()
    subprocess.run([sys.executable,'-B',str(ROOT/'scripts/pd1272_controls.py')]+args,check=True,timeout=min(timeout,max(1,8900-(dt.datetime.now(dt.timezone.utc)-START).total_seconds())))
    clock('child_reaped',seconds=time.monotonic()-begin,args=args)
def run(phase):
    if phase=='pilot':
        call(['checks'])
        for law,lang,model in itertools.product(LAWS[:2],('en','fi'),('P','T')):
            for start in range(0,1024,128):call(['batch','--law',law,'--lang',lang,'--model',model,'--phase','reference','--start',str(start),'--count','128'])
            call(['batch','--law',law,'--lang',lang,'--model',model,'--phase','standin','--start','0','--count','10'])
        call(['pilot'])
    else:
        assert read(R/'PILOT.json')['passed'],'MANDATORY_PILOT_STOP'
        for law,lang,model in itertools.product(LAWS,('en','fi'),('P','T')):
            for start in range(0,2048,128):call(['batch','--law',law,'--lang',lang,'--model',model,'--phase','main','--start',str(start),'--count','128'])
        call(['main_summary'])
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['pilot','main']);run(ap.parse_args().phase)
