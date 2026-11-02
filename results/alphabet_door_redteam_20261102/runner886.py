"""Non-numerical controller; exactly two single-thread numerical children."""
from common886 import *
stage=sys.argv[1];n=int(sys.argv[2]);checkpoint(stage+'_launch',n=n);tic=time.monotonic();children=[]
if stage=='main':assert read(D/'PRE_MAIN.json')['proceed']and read(D/'CONTROLS.json')['passed']and read(D/'CONTROL_REPLAY.json')['passed']
try:
 for slot in [0,1]:
  log=(G/f'{stage}{slot}.log').open('x');p=subprocess.Popen(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(D/'study886.py'),stage,str(n),str(slot),'2'],stdout=log,stderr=subprocess.STDOUT,env=os.environ.copy());children.append((p,log))
 for p,log in children:
  code=p.wait(timeout=max(1,(900 if stage=='pilot'else 2400)-(time.monotonic()-tic)));assert code==0,(p.pid,code)
finally:
 for p,log in children:
  if p.poll()is None:p.terminate();p.wait(timeout=20)
  log.close()
write(D/(stage.upper()+'_WALL.json'),dict(seconds=time.monotonic()-tic,n=n,workers=2));checkpoint(stage+'_both_workers_complete',seconds=time.monotonic()-tic)
