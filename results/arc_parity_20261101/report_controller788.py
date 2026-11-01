print('788_REPORT_CONTROLLER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common788 import *
def run():
 checkpoint('report_controller_before')
 for slot in [0,1]:
  while not(D/f'MAIN_VALIDATION_PART{slot}.json').exists():
   tag='024_validate_main_0'if slot==0 else'022_validate_main_1';p=G/'jobs'/(tag+'.done.json')
   if p.exists():assert read(p)['ok'],read(p)
   heartbeat();assert elapsed()<12600;time.sleep(1)
  assert read(D/f'MAIN_VALIDATION_PART{slot}.json')['passed']
 for slot in [0,1]:queue('026_report',slot,'report788.py',[slot]);queue('027_validate_report',slot,'validate788.py',[slot,'report'])
 queue('028_close',0,'close788.py',[]);checkpoint('report_controller_complete')
if __name__=='__main__':run()
