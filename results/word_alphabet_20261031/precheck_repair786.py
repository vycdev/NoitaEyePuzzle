print('786_PRECHECK_REPAIR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
r=read(D/'REPAIRS.json');r.append(dict(type='PRE_COHORT_NO_VALUE',cause='Additional count-boundary oracle compared scipy binomial tail and integer-rational tail by exact floating equality; roundoff caused AssertionError.',fix='Use tolerance1e-13 relative/1e-16 absolute solely in the independent oracle assertion. Production pair tails and all measurement code unchanged.',scientific_values_changed=False,cohort_rows=0,clock=clock('precheck_repair')));save('REPAIRS.json',r)
st=state();st['controls_done']=False;seal(st)
from controls_extra786 import run
run();st=state();st['controls_done']=True;seal(st)
