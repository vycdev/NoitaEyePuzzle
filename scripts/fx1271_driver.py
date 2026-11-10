"""Timed sequential children; one active puzzle worker, no detached processes."""
from fx1271_common import *
import argparse

def child(args,seconds=120):
    clock('before_batch',command=args)
    start=time.monotonic()
    with (G/'worker.log').open('a') as f:
        cp=subprocess.run([sys.executable,*args],stdout=f,stderr=subprocess.STDOUT,timeout=min(seconds,max(1,8950-(dt.datetime.now(dt.timezone.utc)-START).total_seconds())),check=True)
    clock('batch_reaped',seconds=time.monotonic()-start,returncode=cp.returncode)

def stage1():
    clock('stage1_before');child(['scripts/fx1271_measure.py','init']);child(['scripts/fx1271_measure.py','selected'])
    for tag,total in [('S3',940),('U',6216)]:
        for variant in ('raw','trim1','trim2'):
            for start in range(0,total,200):
                p=G/f'{tag}_{variant}_{start}.json'
                if not p.exists():child(['scripts/fx1271_measure.py','batch','--tag',tag,'--variant',variant,'--start',str(start),'--count','200'])
    child(['scripts/fx1271_measure.py','aggregate']);clock('stage1_complete')
def stage2():
    clock('stage2_before');child(['scripts/fx1271_aliascheck.py'],180);child(['scripts/fx1271_controls.py','freeze'])
    for lang in ('en','fi'):
        for start in range(0,2048,128):
            child(['scripts/fx1271_controls.py','batch','--phase','reference','--law','C0nd','--lang',lang,'--start',str(start),'--count','128'])
        for law in ('W8','L1249'):
            child(['scripts/fx1271_controls.py','batch','--phase','standin','--law',law,'--lang',lang,'--start','0','--count','10'])
    child(['scripts/fx1271_controls.py','pilot']);clock('stage2_driver_complete')
    if not read(R/'PILOT.json')['passed']:return
    stage3()

def stage3():
    clock('stage3_before');n=read(R/'MAIN_BUDGET.json')['per_law_per_language']
    for law in ('C0nd','W16','W12','W8','L1249'):
        for lang in ('en','fi'):
            for start in range(0,n,128):
                child(['scripts/fx1271_controls.py','batch','--phase','main','--law',law,'--lang',lang,'--start',str(start),'--count',str(min(128,n-start))])
    child(['scripts/fx1271_controls.py','main_summary']);clock('stage3_driver_complete')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['stage1','stage2','stage3']);a=ap.parse_args();globals()[a.stage]()
