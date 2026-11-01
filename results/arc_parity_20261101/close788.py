print('788_CLOSE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables788 import *
def run():
 checkpoint('validation_close_before')
 for slot in [0,1]:
  while not(D/f'REPORT_VALIDATION_PART{slot}.json').exists():
   p=G/'jobs'/f'031_validate_report_{slot}.done.json'
   if p.exists():assert read(p)['ok'],read(p)
   heartbeat();assert elapsed()<12900;time.sleep(1)
 for stage in ['pilot','main','report']:
  for slot in [0,1]:assert read(D/(stage.upper()+f'_VALIDATION_PART{slot}.json'))['passed']
 for tag in ['012_controls_0','013_stage1_1','014_moved_1','015_supplement_0','016_legality_0','019_phase_0','019_descriptive_1','020_power_repair_0','023_pins_1','024_bits_supp_1','024_kernel_audit_1','024_preflight_1','024_saved_extra_1','029_no_value_repair_0']:
  p=G/'jobs'/(tag+'.done.json');assert p.exists()and read(p)['ok'],(tag,read(p)if p.exists()else'NOT_DONE')
 build('rehearsal');build('report')
 import validate788
 for slot in [0,1]:validate788.run(slot,'rehearsal')
 import fault_supp788;fault_supp788.run()
 r=read(D/'REPAIRS.json');r['bookkeeping']=[read(D/'TABLE_ADAPTER_BOOKKEEPING.json'),dict(status='BOOKKEEPING_SLIP',receipt='ADDITIONAL_PINS.json',values_changed=0),read(D/'FAULTY_CONSUMERS_SUPPLEMENT.json')];r['descriptive']=[read(D/'DESCRIPTIVE_CORRECTIONS.json'),read(D/'DESCRIPTION_EXTENSION.json'),read(D/'Q4_D0_SAVED_COUNTS.json')];s=state();write(D/'REPAIRS.json',r);seal(s)
 import frame788;frame788.run()
 import spans788;spans788.run()
 import source_rejections788;source_rejections788.run()
 import tied788;tied788.run()
 import runpy
 runpy.run_path(str(D/'freeze_audit788.py'),run_name='__main__')
 import empty788;empty788.run()
 validations={stage:{str(slot):read(D/(stage.upper()+f'_VALIDATION_PART{slot}.json'))for slot in [0,1]}for stage in ['rehearsal','pilot','main','report']};write(D/'VALIDATION.json',dict(passed=True,stages=validations,empty=read(D/'EMPTY_REBUILD.json'),rebuild='REBUILD_CHECK.json',source_checks='Separate direct source constraints, fork/no24 clauses; independent781 record suffix reconstruction; full seed/object replay of8 balanced trials per stage',all_originals_separate_physical_reencrypt_and_decode=True,all_nulls_parent_channel_replayed=True,independent_detector='16 balanced per primary plus every CMm5 corner',Omega_recount=True))
 import delivery788;delivery788.run();checkpoint('science_complete')
if __name__=='__main__':run()
