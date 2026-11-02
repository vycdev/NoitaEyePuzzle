"""Two numerical children maximum. Controller waits; no busy loop."""
from common887 import *
stage=sys.argv[1];n=int(sys.argv[2]);checkpoint(stage+'_launch',n=n);t=time.monotonic();children=[]
if stage.startswith('main_'):
 assert read(D/'FREEZE.json')['proceed'];assert read(D/'CONTROLS.json')['passed'];(G/'main_null').mkdir(exist_ok=True)
limit=3000
if stage=='main_test':limit=min(limit,3600-read(D/'MAIN_TRAIN_TIMING.json')['wall_seconds'])
try:
 for text in ['SB3L','FSL']:
  log=(G/(stage+'_'+text+'.log')).open('x');p=subprocess.Popen(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(D/'experiment887.py'),stage,str(n),text],stdout=log,stderr=subprocess.STDOUT,env=os.environ.copy());children.append((p,log))
 for p,log in children:assert p.wait(timeout=min(max(1,limit-(time.monotonic()-t)),max(1,11500-elapsed())))==0,(stage,p.pid)
finally:
 for p,log in children:
  if p.poll()is None:p.terminate();p.wait(timeout=20)
  log.close()
write(D/(stage.upper()+'_TIMING.json'),dict(wall_seconds=time.monotonic()-t,sum_worker_seconds=sum(read(D/(stage.upper()+'_'+text+'.json'))['seconds']for text in ['SB3L','FSL'])));checkpoint(stage+'_both_complete',seconds=time.monotonic()-t)
