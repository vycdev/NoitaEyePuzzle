#!/usr/bin/env python3
import json,signal,time,datetime
from model235 import HERE
from routes275 import process,audit,g
case=223001000
r=process(case,'cp',0.001);assert r['status']=='TIMEOUT' and audit(case,'cp',r)['status']=='UNKNOWN';assert not (g/f'{case}_cp.raw.json').exists()
def stop(*_):raise KeyboardInterrupt('test interruption')
old=signal.signal(signal.SIGALRM,stop);signal.setitimer(signal.ITIMER_REAL,0.5)
try:
 try:process(case,'cp',60);raise AssertionError('no interruption')
 except KeyboardInterrupt:pass
finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)
assert not (g/f'{case}_cp.raw.json').exists()
(HERE/'PROCESS_CONTROLS275.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'live_timeout':'PASS: worker killed and reaped; no raw output, UNKNOWN','live_interrupt':'PASS: worker killed and reaped; no raw output','timeout_wall_seconds':r['wall_seconds']},indent=2)+'\n')
