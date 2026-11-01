print('785_OPERATIONAL_RECEIPT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from consumers785 import *
receipt=read('OWN_HELPER_CLEANUP.json');assert len(receipt['matches'])==1
st=ledger(D/'CONTROL_LEDGER.json');st['controls_pass']=False;st['operational_failure']='Initial interrupted constructor child retained after tool session closed; exact owned argv lookup identifies PID35365. OS sandbox rejected SIGTERM with EPERM; original session11700 is unavailable. Required worker cap and helper shutdown cannot be certified. No retry or bypass of signal denial.';seal(st)
save('OPERATIONAL_FAILURE.json',dict(kind='FAILED_CONTROL',reason=st['operational_failure'],own_helper=receipt['matches'][0],search_results_preserved=True,scope='No model, input, budget, first-class value or method changed. Remaining phases use one additional numerical worker, counting the retained child in the two-worker total.',next_required='Owner-permitted supervisor cleanup before another numerical campaign',checkpoint=clock('operational_failed_control')))
r=read('REPAIRS.json');r.append(dict(phase='main',kind='external_blocker',counted=False,reason=st['operational_failure']));save('REPAIRS.json',r)
