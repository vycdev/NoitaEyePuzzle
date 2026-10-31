print('776_START_PILOT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
repair('pre_no_value','A premature pilot invocation was stopped by the checklist readiness assertion before loading books or making any trial. The completed control seal is now verified before restart.',log='generated/pilot_launch0.log',synthetic_trials_emitted=0)
s=state();s['repairs']=load(P/'REPAIRS.json');seal(s);z=load(P/'CONTROL_SEAL.json');z['ledger_hash']=sha(P/'CONTROL_LEDGER.json');save('CONTROL_SEAL.json',z)
runpy.run_path(str(P/'pilot776.py'),run_name='__main__')
