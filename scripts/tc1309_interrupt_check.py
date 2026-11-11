"""Verify owned native-child cleanup without counting another puzzle recovery."""
from tc1309_run import *

def main():
 if LIMIT-clock('interrupt_check_before')<150:
  dump('INTERRUPT_CHECK',dict(status='NOT_RUN_TIME_LIMIT'));return
 tag='interrupt_check';assert not(G/'outputs'/(tag+'.json')).exists()
 write(G/'inputs'/(tag+'.json'),read(G/'inputs/positive1.json'))
 beg=time.monotonic();fd=(G/'outputs'/(tag+'.log')).open('w')
 c=subprocess.Popen([PY,'-B',str(ROOT/'scripts/tc1309_run.py'),'solve',tag,'cal'],stdout=fd,stderr=subprocess.STDOUT)
 event('CONTROLLERS',dict(event='launch',tag=tag,pid=c.pid,expected_interruption=True))
 try:
  native=None
  # Bounded one-second polling; the parent sleeps while its owned child works.
  while time.monotonic()-beg<60:
   rr=[json.loads(x)for x in(R/'CHILDREN.jsonl').read_text().splitlines()]
   native=next((r for r in rr if r['event']=='launch'and r['tag']==tag+'_native'),None)
   if native:break
   assert c.poll()is None,'CONTROL_EXITED_BEFORE_NATIVE'
   time.sleep(1)
  assert native,'NATIVE_NOT_REACHED_WITHIN60S'
  c.terminate();rc=c.wait(timeout=15)
 finally:
  if c.poll()is None:c.terminate();c.wait(timeout=15)
  fd.close();event('CONTROLLERS',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,expected_interruption=True))
 rr=[json.loads(x)for x in(R/'CHILDREN.jsonl').read_text().splitlines()]
 ended=next(r for r in rr if r['event']=='reap'and r['tag']==tag+'_native')
 assert ended['pid']==native['pid']and ended['reaped']and ended['returncode']!=0 and rc!=0
 assert not(G/'outputs'/(tag+'.json')).exists(),'INTERRUPTED_CONTROL_MUST_NOT_BECOME_SELECTED_OUTPUT'
 assert 'OWN_CONTROLLER_TERMINATED'in(G/'outputs'/(tag+'.log')).read_text()
 dump('INTERRUPT_CHECK',dict(status='PASS',tag=tag,seconds=time.monotonic()-beg,controller_exit=rc,native_exit=ended['returncode'],native_reaped=True,uncounted=True,source=pin(Path(__file__))))
 print('Owned native child interrupted and reaped; no selected puzzle output.',flush=True)

if __name__=='__main__':main()
