print('787_PHASE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables787 import *
def run():
 checkpoint('phase_before')
 for slot in [0,1]:
  p=G/'jobs'/f'010_validate_pilot_{slot}.done.json'
  while not p.exists():
   assert elapsed()<1800,'pilot/validation phase time guard';heartbeat();time.sleep(1)
  assert read(p)['ok'],read(p)
 finishpilot();s=state()
 if not s['instrument']:
  write(D/'MAIN_STATUS.json',dict(status='NOT_RUN',reason='INSTRUMENT_WEAK'));return
 a=read(D/'MAIN_ALLOCATION.json')
 if a['n']!=4096:
  from power787 import run as planning
  planning(a['n'],a['nulln'])
 for slot in [0,1]:queue('015_main',slot,'cohort787.py',[slot,'main',a['n']])
 checkpoint('main_launched',allocation=a)
if __name__=='__main__':run()
