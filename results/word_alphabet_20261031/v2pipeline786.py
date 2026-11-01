print('786_V2_PIPELINE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v2context786 import *

def run():
 clock('v2_before');assert read(D/'BOUNDARY_REPAIR1.json')['passed'];assert not (D/'generated/RETIRE_FIRST_COHORT').exists()
 assert read(D/'FAST_MERGED_CYCLE_CONTROLS.json')['passed']
 checklist=read(D/'CONTROL_CHECKLIST.json');checklist['entries']['S2']['receipt']='BOUNDARY_REPAIR1.json';checklist['entries']['closures_m']['receipt']='FAST_MERGED_CYCLE_CONTROLS.json';checklist['fresh_ordering']=clock('all_controls_before_fresh_cohort');save('CONTROL_CHECKLIST.json',checklist)
 # Preserve every overwritten first-attempt receipt. Ignored raw bulk stays put.
 names=['SOURCE_CENSUS.json','SOURCE_CENSUS_FINAL.json','BATCHING_EQUIVALENCE.json','STAGE2_CENSUS_CHECKPOINT.json','STAGE2_COUNTER_RECONCILIATION_CHECKPOINT.json','H83_DOUBLES.json','STAGE2_H83_CHECKPOINT.json','INSTRUMENT.json','STAGE3_INSTRUMENT_CHECKPOINT.json','PRE_PILOT_FREEZE.json','PILOT_PROGRESS.json','PILOT_COUNTS.json','PILOT_TABLES.json','PILOT_TABLES.md','PILOT_CHECKPOINT.json']
 import shutil
 archive=D/'generated/retired1_receipts'
 for name in names:
  p=D/name
  if p.exists():shutil.copyfile(p,archive/name)
 save('FRESH_REDRAW_FREEZE.json',dict(clock=clock('fresh_redraw_freeze'),logic_repairs=state()['repairs']['logic'],retired1=dict(source_rows=12288,pilot_packets=sum(1 for _ in rows(D/'generated/pilot/packets.jsonl')),receipts={p.name:sha(p) for p in archive.iterdir()}),seeds=dict(census=806000000,pilot=826000000,main=846000000,report=866000000,H83=886000000,instrument=906000000),range_width=9000000,all_ranges_disjoint=True,no_cell_source_machine_vocabulary_or_rule_change=True,control_before_fresh_cohort=sha(D/'BOUNDARY_REPAIR1.json')))
 from census786v2 import run as census_run
 from reconcile786 import run as reconcile
 from h83_786v2 import run as h83
 from instrument786v2 import run as instrument
 from cohort786v2 import run as cohort
 from power786 import run as power
 census_run();reconcile();h83();instrument()
 if not state()['instrument']:
  save('RULE_STOP.json',dict(reason='INSTRUMENT_WEAK prescribed stop after fresh calibration',main='NOT_RUN',clock=clock('stage3_v2_stop')));return
 save('PRE_PILOT_FREEZE.json',dict(clock=clock('before_first_fresh_pilot'),science_code={n:sha(D/n) for n in ['base786.py','cipher786.py','codec786.cpp','cycles786.cpp','cycles786.py','source786.cjs','cohort786v2.py','reduce786.py','power786.py','census786v2.py','v2context786.py']},controls=state()['controls_done'],instrument=read(D/'INSTRUMENT.json'),source_census_complete=True,logic_repair1='BOUNDARY_REPAIR1.json; all initial study source/pilot draws retired',fresh_redraw=True))
 cohort('pilot',256,64);power();clock('stage4_fresh_before');cohort('main',2048,1024)
 from report_cells786v2 import run as report
 report()
if __name__=='__main__':run()
