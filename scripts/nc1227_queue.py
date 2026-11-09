"""Two owned single-thread puzzle workers, no unrelated process inspection."""
from nc1227_common import *
def main():
 pushed('PILOT_FREEZE1227');todo=['C83','C41_42','C27_28_28','MULTIPLY','TWO_CYCLE','D83','IDENTITY'];active={};deadline=dt.datetime.fromisoformat(read(R/'PILOT_FREEZE1227.json')['stage1_deadline'])-dt.timedelta(minutes=8);last=0
 try:
  while todo or active:
   while todo and len(active)<2 and dt.datetime.now(dt.timezone.utc)<deadline:
    kind=todo.pop(0);clock('launch:'+kind,True);log=(G/f'logs/pilot_{kind}.log').open('w');p=subprocess.Popen([PY,'scripts/nc1227_pilot.py',kind],stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy());active[kind]=(p,log,time.monotonic());event('CHILDREN1227',dict(action='launch',kind=kind,pid=p.pid))
   if dt.datetime.now(dt.timezone.utc)>=deadline:
    for kind,(p,log,tick)in active.items():
     if p.poll()is None:p.terminate()
    todo=[]
   for kind,(p,log,tick)in list(active.items()):
    if p.poll()is not None:
     code=p.wait();log.close();event('CHILDREN1227',dict(action='reaped',kind=kind,pid=p.pid,code=code,seconds=time.monotonic()-tick));print('finished',kind,code,flush=True);del active[kind]
   if time.monotonic()-last>30:
    print('workers',[(k,round(time.monotonic()-v[2]))for k,v in active.items()],'pending',todo,flush=True);clock('pilot_queue');last=time.monotonic()
   if active:time.sleep(1)
 finally:
  for kind,(p,log,tick)in active.items():
   if p.poll()is None:p.terminate()
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();p.wait()
   log.close();event('CHILDREN1227',dict(action='reaped_finally',kind=kind,pid=p.pid))
if __name__=='__main__':main()
