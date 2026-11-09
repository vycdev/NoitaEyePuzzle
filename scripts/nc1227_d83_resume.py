"""One amended fresh D83 worker alongside the original two-cycle worker."""
from nc1227_common import *
def main():
 pushed('D83_AMENDMENT1227');clock('amended_D83_launch',True);deadline=dt.datetime.fromisoformat(read(R/'PILOT_FREEZE1227.json')['stage1_deadline'])-dt.timedelta(minutes=8);log=(G/'logs/pilot_D83_amended.log').open('w');p=subprocess.Popen([PY,'scripts/nc1227_pilot.py','D83'],stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy());event('CHILDREN1227',dict(action='amended_D83_launch',pid=p.pid));tick=time.monotonic();last=0
 try:
  while p.poll()is None:
   if dt.datetime.now(dt.timezone.utc)>=deadline:p.terminate()
   if time.monotonic()-last>30:clock('amended_D83');print('amended D83 elapsed',round(time.monotonic()-tick),flush=True);last=time.monotonic()
   time.sleep(1)
  code=p.wait();event('CHILDREN1227',dict(action='amended_D83_reaped',pid=p.pid,code=code,seconds=time.monotonic()-tick));print('amended D83 finished',code,flush=True)
 finally:
  if p.poll()is None:p.terminate()
  try:p.wait(timeout=5)
  except subprocess.TimeoutExpired:p.kill();p.wait()
  log.close()
if __name__=='__main__':main()
