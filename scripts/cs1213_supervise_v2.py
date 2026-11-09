"""Same disk/awake watchdog, with the live log in ignored storage to avoid Git races."""
from cs1213_common import *
import signal

def main():
 label=sys.argv[1];cap=float(sys.argv[2]);cmd=[PY,*sys.argv[3:]];assert len(cmd)>1 and Path(cmd[1]).name.startswith('cs1213_');clock('supervise_'+label);worker_policy('supervise_'+label);disk('supervise_before_'+label)
 watchpath=G/f'logs/{label}.disk_watch.jsonl'
 def watch(x):
  with watchpath.open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
 log=(G/f'logs/{label}.supervised.log').open('w');started=utc();t=time.monotonic();p=subprocess.Popen(cmd,cwd=ROOT,env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT,start_new_session=True);beat=0;reason='EXIT'
 write(G/f'logs/{label}.pid.json',dict(pid=p.pid,command=cmd,started=started,owned_process_group=True))
 try:
  while p.poll()is None:
   now=time.monotonic();elapsed=now-t
   if now-beat>=30:
    free=shutil.disk_usage(ROOT).free;watch(dict(label=label,pid=p.pid,free_bytes=free,seconds=elapsed));beat=now
    if free<3*1024**3:reason='DISK_BELOW3GiB';break
   if elapsed>=cap:reason='STAGE_TIME_LIMIT';break
   if(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<=300:reason='TASK_TIME_LIMIT';break
   time.sleep(1)
 finally:
  if p.poll()is None:
   os.killpg(p.pid,signal.SIGINT)
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
  else:p.wait()
  log.close();dump('SUPERVISED_'+label,dict(utc=utc(),started=started,pid=p.pid,command=cmd,seconds=time.monotonic()-t,cap=cap,returncode=p.returncode,reason=reason,reaped=True,own_process_group_only=True,watch_log=pin(watchpath),watch_writes_ignored_storage_until_child_exit=True))
 if p.returncode:raise SystemExit(p.returncode)
if __name__=='__main__':main()
