print('787_POSTMAIN_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables787 import *
def run():
 checkpoint('postmain_before')
 for slot in [0,1]:
  p=G/'jobs'/f'015_main_{slot}.done.json'
  while not p.exists():
   assert elapsed()<11700,'main/validation reserve';heartbeat();time.sleep(1)
  assert read(p)['ok'],read(p)
 finishmain()
 for slot in [0,1]:
  if not(G/'jobs'/f'021_validate_main_{slot}.json').exists():queue('021_validate_main',slot,'validate787.py',[slot,'main'])
  queue('022_report',slot,'reportcell787.py',[slot])
  if read(D/'MAIN_ALLOCATION.json')['reportn']:queue('023_validate_report',slot,'validate787.py',[slot,'report'])
 queue('020_gap2_exact',0,'gap2_exact787.py',[])
 checkpoint('postmain_jobs_queued')
if __name__=='__main__':run()
