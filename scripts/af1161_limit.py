"""Foreground puzzle child: fail-closed ps RSS monitor, timed kill and reap."""
import os, subprocess, sys, time, json
cap=float(sys.argv[1]);start=time.monotonic();peak=0;why=None
p=subprocess.Popen([sys.executable,*sys.argv[2:]])
try:
 while p.poll() is None:
  try:
   q=subprocess.run(['ps','-o','rss=','-p',str(p.pid)],capture_output=True,text=True,timeout=2)
   if p.poll() is not None:break
   if q.returncode or not q.stdout.strip():raise RuntimeError('ps monitor unavailable')
   rss=int(q.stdout.strip())*1024;peak=max(peak,rss)
   if rss>6*1024**3:why='MEMORY6GIB';break
  except Exception as e:
   if p.poll() is None:why='MONITOR_FAILURE:'+str(e);break
  if time.monotonic()-start>=cap:why='TIME';break
  time.sleep(.5)
 if why:p.kill()
 rc=p.wait()
finally:
 if p.poll() is None:p.kill();p.wait()
print('OWN_CHILD_LIMIT '+json.dumps(dict(pid=p.pid,reason=why,peak_rss=peak,cap=cap,reaped=True)),flush=True)
sys.exit(125 if why and why.startswith('MONITOR') else 124 if why else rc)
