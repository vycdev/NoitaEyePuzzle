"""Optional exact-PID guard; process inventory is never required or queried."""
from cs1213_common import *
import signal

def main():
 assert len(sys.argv)==2,'Supply a PID recorded by cs1213_supervise.py; never search other processes.'
 pid=int(sys.argv[1]);worker_policy('attach_guard');disk('attach_guard')
 while True:
  try:os.kill(pid,0)
  except ProcessLookupError:break
  free=shutil.disk_usage(ROOT).free;event('ATTACHED_DISK1213',dict(pid=pid,free_bytes=free))
  if free<3*1024**3:os.kill(pid,signal.SIGINT);break
  time.sleep(30)
if __name__=='__main__':main()
