print('786_V3_PIPELINE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v3context786 import *

def run():
 clock('final_cipher_redraw_before');assert read(D/'NO_VALUE_REPAIR2.json')['passed'];assert not (D/'generated/RETIRE_FIRST_COHORT').exists();assert state()['repairs']['logic']==2
 import shutil
 archive=D/'generated/retired2_receipts'
 for name in ['PRE_PILOT_FREEZE.json','PILOT_PROGRESS.json','PILOT_COUNTS.json','PILOT_TABLES.json','PILOT_TABLES.md','PILOT_CHECKPOINT.json','POWER.json','STAGE3_POWER_CHECKPOINT.json','MAIN_ALLOCATION.json']:
  p=D/name
  if p.exists():shutil.copyfile(p,archive/name)
 retired=read(archive/'PILOT_COUNTS.json');assert not retired['no_value'];assert sum(1 for _ in rows(D/'generated/v2/main/packets.jsonl'))==0
 save('FINAL_CIPHER_REDRAW_FREEZE.json',dict(clock=clock('before_final_fresh_pilot'),seeds=dict(pilot=926000000,main=946000000,report=966000000),source_census_seed=806000000,source_census_unchanged_hash=sha(G/'source_census_rows.jsonl'),source_scope='Source-only census reads no cipher/null no-value gate; none of its retained measurements or filters changes. All affected cipher draws are fresh.',retired2=dict(pilot_packets=sum(retired['actual'].values()),main_packets=0,all_no_value_counts_zero=True,receipts={p.name:sha(p) for p in archive.iterdir()}),logic_repairs=2,all_controls_before_new_cipher=True,control_receipts=['NO_VALUE_REPAIR2.json','BOUNDARY_REPAIR1.json','FINALIZER_REHEARSAL.json','FAST_MERGED_CYCLE_CONTROLS.json','INDEPENDENT_CYCLE_CONTROLS.json','SOURCE_REBUILD_CONTROLS.json','INDEPENDENT_VOCABULARY_CHECK.json'],models_sources_vocabularies_card_nulls_reference_key_laws_unchanged=True))
 protocol=read(D/'PROTOCOL.json');protocol['no_value_rule']='781 inherited: strictly above1% cipher/null no-value rate makes INCOMPLETE; source failures have no threshold.';save('PROTOCOL.json',protocol)
 science=['base786.py','cipher786.py','codec786.cpp','cycles786.cpp','cycles786.py','source786.cjs','cohort786v3.py','reduce786.py','power786.py','census786.py','v3context786.py','finalize786.py']
 save('PRE_PILOT_FREEZE.json',dict(clock=clock('before_first_final_pilot'),science_code={n:sha(D/n) for n in science},controls=state()['controls_done'],instrument=read(D/'INSTRUMENT.json'),source_census_complete=True,logic_repair2='NO_VALUE_REPAIR2.json; every affected pilot/main draw retired',fresh_redraw=True))
 from cohort786v3 import run as cohort
 from power786 import run as power
 cohort('pilot',256,64);power();clock('stage4_final_before');cohort('main',2048,1024)
 from report_cells786v3 import run as report
 report()
if __name__=='__main__':run()
