"""Timed direct-child libproc monitor. ESRCH is an exit only after wait4 confirms it."""
from m105_1200_common import *
import ctypes,errno,signal
LIB=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
LIB.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];LIB.proc_pidinfo.restype=ctypes.c_int
def sample(pid):
 buf=ctypes.create_string_buffer(96);ctypes.set_errno(0);got=LIB.proc_pidinfo(pid,4,0,buf,96);err=ctypes.get_errno()
 return (int((ctypes.c_uint64*2).from_buffer(buf)[1]),int(ctypes.c_int.from_buffer(buf,84).value),0)if got==96 else (None,None,err)
def run(command,cap,receipt,stdin=None,stdout=None,heartbeat=None,memory=6*1024**3):
 started=time.monotonic();child=subprocess.Popen(command,stdin=stdin,stdout=stdout,stderr=subprocess.STDOUT,cwd=ROOT);status=usage=None;peak=threads=faults=esrch=0;reason=None;lastbeat=started
 old={}
 def stop(s,f):raise InterruptedError('owned supervisor interrupted')
 for sig in (signal.SIGTERM,signal.SIGINT):old[sig]=signal.signal(sig,stop)
 try:
  while True:
   pid,s,u=os.wait4(child.pid,os.WNOHANG)
   if pid:status,usage=s,u;break
   rss,nt,err=sample(child.pid)
   if rss is None:
    # The sampled PID belongs to this controller. Never infer a monitor fault
    # from the normal gap between a final libproc read and waitpid/wait4.
    pid,s,u=os.wait4(child.pid,os.WNOHANG)
    if pid:status,usage=s,u;esrch+=int(err==errno.ESRCH);break
    if err!=errno.ESRCH:faults+=1
   else:
    faults=0;peak=max(peak,rss);threads=max(threads,nt)
    if rss>memory:reason='MEMORY'
   if faults>=3:reason='MONITOR_FAULT'
   if time.monotonic()-started>cap:reason=reason or 'TIME'
   if reason:break
   if heartbeat and time.monotonic()-lastbeat>=30:heartbeat();lastbeat=time.monotonic()
   time.sleep(.1)
 except InterruptedError:reason='INTERRUPTED'
 finally:
  if status is None:
   try:os.kill(child.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   _,status,usage=os.wait4(child.pid,0)
  child.returncode=os.waitstatus_to_exitcode(status)
  for sig,handler in old.items():signal.signal(sig,handler)
 peak=max(peak,int(usage.ru_maxrss));reason=reason or ('EXIT'if child.returncode==0 else 'CHILD_ERROR')
 x=dict(reason=reason,returncode=child.returncode,seconds=time.monotonic()-started,cap_seconds=cap,peak_rss_bytes=peak,peak_threads=threads,reaped=True,confirmed_ESRCH_exits=esrch,monitor_faults=int(reason=='MONITOR_FAULT'),command=command)
 write(receipt,x)
 with (R/'CHILDREN1200.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 return x
def racetest():
 rows=[]
 for i in range(200):
  rd,wr=os.pipe();pid=os.fork()
  if pid==0:
   os.close(wr);os.read(rd,1);os._exit(0)
  os.close(rd);first=sample(pid);assert first[0]is not None,first
  os.write(wr,b'x');os.close(wr);time.sleep(.01)
  second=sample(pid)
  for _ in range(10):
   if second[0]is None:break
   time.sleep(.01);second=sample(pid)
  # Darwin may retain task info for a zombie; reaping then sampling reproduces
  # the identical stale-PID ESRCH gap without ever sampling an unrelated PID.
  got,status,usage=os.wait4(pid,0)
  if second[0]is not None:second=sample(pid)
  assert got==pid and os.waitstatus_to_exitcode(status)==0
  assert second[0]is None and second[2]==errno.ESRCH,second
  rows.append(dict(case=i,live_read=True,exit_read_errno=second[2],wait4_confirmed=True))
 dump('SUPERVISOR_FIX1200',dict(utc=utc(),tests=200,ESRCH_exits=200,faults=0,all_reaped=True,rows=rows,source=pin(Path(__file__)),normal_exit_requires_waitpid_confirmation=True))
if __name__=='__main__':racetest()
