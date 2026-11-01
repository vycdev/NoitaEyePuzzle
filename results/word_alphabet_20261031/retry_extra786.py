print('786_RETRY_EXTRA_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
r=read(D/'REPAIRS.json');r.append(dict(type='PRE_COHORT_NO_VALUE',cause='The independent power-boundary fixture inherited controls_done=False from the previous intentionally incomplete production control ledger.',fix='Set controls_done=True in the fixture ledger only; retain incomplete production state until checks pass.',scientific_values_changed=False,cohort_rows=0,clock=clock('precheck_fixture_repair')));save('REPAIRS.json',r)
from controls_extra786 import run
run();st=state();st['controls_done']=True;seal(st)
