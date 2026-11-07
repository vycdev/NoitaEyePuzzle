"""Foreground puzzle child: fail-closed ps RSS monitor, timed kill and reap.

A denied monitor is retried once before any solver is started. Both denials
mean CAPPED, even if another monitoring API might be available.
"""
import os, signal, subprocess, sys, time, json
cap=float(sys.argv[1]);start=time.monotonic();peak=0;why=None;p=None;failures=[]
def rss_for(pid):
 q=subprocess.run(['ps','-o','rss=','-p',str(pid)],capture_output=True,text=True,timeout=2)
 if q.returncode or not q.stdout.strip():raise RuntimeError('ps RSS unavailable: '+q.stderr.strip())
 return int(q.stdout.strip())*1024
for attempt in range(2):
 try:rss_for(os.getpid());break
 except Exception as e:failures.append(dict(attempt=attempt+1,error=repr(e)))
else:
 print('OWN_CHILD_LIMIT '+json.dumps(dict(reason='MONITOR_FAILURE',attempts=failures,solver_started=False,cap=cap,reaped=True)),flush=True);sys.exit(125)
def stop(signum,frame):
 if p is not None and p.poll() is None:p.kill();p.wait()
 raise SystemExit(124)
signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
p=subprocess.Popen([sys.executable,*sys.argv[2:]])
try:
 while p.poll() is None:
  try:
   rss=rss_for(p.pid);peak=max(peak,rss)
   if rss>6*1024**3:why='MEMORY6GIB';break
  except Exception as e:
   if p.poll() is None:why='MONITOR_FAILURE:'+repr(e);break
  if time.monotonic()-start>=cap:why='TIME';break
  time.sleep(.5)
 if why:p.kill()
 rc=p.wait()
finally:
 if p.poll() is None:p.kill();p.wait()
print('OWN_CHILD_LIMIT '+json.dumps(dict(pid=p.pid,reason=why,peak_rss=peak,cap=cap,reaped=True)),flush=True)
sys.exit(125 if why and why.startswith('MONITOR') else 124 if why else rc)
