"""Timed direct-child libproc monitor. ESRCH is an exit only after wait4 confirms it."""
from m1r1210_bp_common import *
from m1r1210_common import disk
import ctypes,errno,signal
LIB=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
LIB.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];LIB.proc_pidinfo.restype=ctypes.c_int
def sample(pid):
 buf=ctypes.create_string_buffer(96);ctypes.set_errno(0);got=LIB.proc_pidinfo(pid,4,0,buf,96);err=ctypes.get_errno()
 return (int((ctypes.c_uint64*2).from_buffer(buf)[1]),int(ctypes.c_int.from_buffer(buf,84).value),0)if got==96 else (None,None,err)
def run(command,cap,receipt,stdin=None,stdout=None,heartbeat=None,memory=6*1024**3,_owned_child=None,_sample_hook=None,_started_file=None):
 assert disk('before_child'), 'DISK_GUARD_BELOW_5_GiB'
 started=time.monotonic();lastdisk=started;child=_owned_child or subprocess.Popen(command,stdin=stdin,stdout=stdout,stderr=subprocess.STDOUT,cwd=ROOT);status=usage=None;peak=threads=faults=esrch=0;reason=None;lastbeat=started
 if _started_file:write(_started_file,dict(owned_child_launched=True,utc=utc()))
 old={}
 def stop(s,f):raise InterruptedError('owned supervisor interrupted')
 for sig in (signal.SIGTERM,signal.SIGINT):old[sig]=signal.signal(sig,stop)
 try:
  while True:
   pid,s,u=os.wait4(child.pid,os.WNOHANG)
   if pid:status,usage=s,u;break
   rss,nt,err=(_sample_hook or sample)(child.pid)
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
   if time.monotonic()-lastdisk>=600:
    if not disk('ten_minute_child'):reason='DISK_GUARD'
    lastdisk=time.monotonic()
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
 with (R/'CHILDREN1210.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 return x
def racetest():
 import types
 rows=[];initial=R/'SUPERVISOR_FIX1210.json'
 if initial.exists()and not(G/'outputs/SUPERVISOR_FIX1210_initial.json').exists():write(G/'outputs/SUPERVISOR_FIX1210_initial.json',read(initial))
 for i in range(200):
  rd,wr=os.pipe();pid=os.fork()
  if pid==0:
   os.close(wr);os.read(rd,1);os._exit(0)
  os.close(rd);reads=[0]
  def hook(owned_pid):
   reads[0]+=1
   if reads[0]==1:
    first=sample(owned_pid);assert first[0]is not None;return first
   # Release only after run()'s next WNOHANG has confirmed a live child.
   # The child exits strictly between the two task-info reads. The unchanged
   # production monitor must classify ESRCH and confirm exit through wait4.
   os.write(wr,b'x');os.close(wr)
   for _ in range(200):
    time.sleep(.005);second=sample(owned_pid)
    if second[0]is None:assert second[2]==errno.ESRCH;return second
   raise RuntimeError('Expected own-child exit did not occur')
  receipt=G/f'logs/race_{i:03d}.resource.json';m=run(['owned_fork_standin',str(i)],5,receipt,_owned_child=types.SimpleNamespace(pid=pid,returncode=None),_sample_hook=hook)
  assert m['reason']=='EXIT'and m['confirmed_ESRCH_exits']==1 and m['monitor_faults']==0 and m['reaped']
  rows.append(dict(case=i,live_read=True,exit_read_errno=errno.ESRCH,wait4_confirmed=True,production_run_loop=True))
 dump('SUPERVISOR_FIX1210',dict(utc=utc(),tests=200,ESRCH_exits=200,faults=0,all_reaped=True,rows=rows,source=pin(Path(__file__)),normal_exit_requires_waitpid_confirmation=True,initial_probe_receipt=pin(G/'outputs/SUPERVISOR_FIX1210_initial.json')if(G/'outputs/SUPERVISOR_FIX1210_initial.json').exists()else None))
def watch():
 import argparse,fcntl
 ap=argparse.ArgumentParser();ap.add_argument('--watch',type=Path,required=True);a=ap.parse_args();x=read(a.watch)
 # The watchdog outlives an abruptly killed job controller. An exclusive
 # per-call lock prevents a second watchdog from launching the same puzzle.
 with open(x['lock'],'a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  if Path(x['receipt']).exists():return
  with open(x['log'],'a')as log:run(x['command'],x['cap'],x['receipt'],stdout=log,_started_file=x.get('ready'))
if __name__=='__main__':
 if len(sys.argv)>1:watch()
 else:racetest()
