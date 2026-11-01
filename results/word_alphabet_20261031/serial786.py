print('786_SERIAL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *

def run():
 from reconcile786 import run as reconcile
 from h83_786 import run as h83
 from instrument786 import run as instrument
 from cohort786 import run as cohort
 from power786 import run as power
 reconcile();h83();instrument()
 if not state()['instrument']:
  save('RULE_STOP.json',dict(reason='INSTRUMENT_WEAK prescribed stop',main='NOT_RUN',clock=clock('stage3_stop')));return
 save('PRE_PILOT_FREEZE.json',dict(clock=clock('before_first_pilot'),science_code={n:sha(D/n) for n in ['base786.py','cipher786.py','codec786.cpp','source786.cjs','cohort786.py','reduce786.py','power786.py','census786.py']},controls=state()['controls_done'],instrument=read(D/'INSTRUMENT.json'),source_census_complete=True,first_study_arm_cipher=False,bookkeeping='Constructor retry batching preserves every recipe and trial+=9 draw; all filter counts reconciled before pilot.'))
 cohort('pilot',256,64);power();clock('stage4_before');cohort('main',2048,1024)
 from report_cells786 import run as report
 report()
if __name__=='__main__':run()
