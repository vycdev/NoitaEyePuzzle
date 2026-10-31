print('782_PIPELINE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
def run():
 import power782 as P,saved782 as S1,audit782 as S2,cohort782 as H
 import control_extra782 as E
 E.run();S1.run();S2.run()
 H.run('pilot',256,64,64,0);H.pilot_finish();P.run()
 if not state()['instrument']:
  save('RULE_STOP.json',dict(reason='INSTRUMENT_WEAK prescribed stop; main NOT_RUN',clock=clock('instrument_rule_stop')));return
 H.main();H.finish();checkpoint('main_complete')
