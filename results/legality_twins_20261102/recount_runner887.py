from common887 import *
children=[];tic=time.monotonic();checkpoint('stage4_recount_launch')
try:
 for text in ['SB3L','FSL']:
  log=(G/('recount_'+text+'.log')).open('x');p=subprocess.Popen(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(D/'recount887.py'),text],stdout=log,stderr=subprocess.STDOUT);children.append((p,log))
 for p,f in children:assert p.wait(timeout=max(1,11700-elapsed()))==0
finally:
 for p,f in children:
  if p.poll()is None:p.terminate();p.wait(timeout=20)
  f.close()
r={text:read(D/('RECOUNT_'+text+'.json'))for text in ['SB3L','FSL']};write(D/'RECOUNT.json',dict(passed=all(q['passed']for q in r.values()),texts=r,wall_seconds=time.monotonic()-tic));checkpoint('stage4_recount_complete')
