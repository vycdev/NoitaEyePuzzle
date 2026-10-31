print('READY_AND_RUN761',flush=True)
import faulthandler;faulthandler.enable()
import pathlib,sys,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
r=load(P/'REPAIRS.json');r['preblock_no_value'].append(dict(reason='Full-row pre-cohort adapter rejected missing source metadata w/sites/plan_hash before a scientific table was emitted. Added those unchanged source fields to serialized packets; all numerical encoder values unchanged.'));save('REPAIRS.json',r);seal_ledger()
for n in('full_labels761.py','final_precohort761.py','stage2_761.py','stage3_761.py'):
 runpy.run_path(str(P/n),run_name='__main__')
