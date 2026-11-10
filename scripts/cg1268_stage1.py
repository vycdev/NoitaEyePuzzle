"""Stage gate: legality verdict, checkpoint, exact correctness,18-case diagnosis."""
from cg1268_common import *
def main():
 while not(R/'CONTROL_REPAIR1268.json').exists():
  clock('wait_for_stage0_control',True);time.sleep(10)
 control=read(R/'CONTROL_REPAIR1268.json')
 assert not control['legality_error']and control['status']in ('SAT','UNSAT','CAPPED')
 assert read(R/'STAGE0_CHECKS1268.json')['status']=='PASS'
 dump('STAGE0_1268',dict(status='PASS',utc=utc(),elapsed=clock('stage0_complete'),reader_selector_applied=True,control=control))
 checkpoint('Stage0 legality repair passes known-key and finite-set checks')
 clock('stage1_begin')
 subprocess.run([PY,'-B','scripts/cg1268_checks.py'],check=True)
 checkpoint('Stage1 exact membership finite solution sets and faults pass')
 subprocess.run([PY,'-B','scripts/cg1268_diagnose.py'],check=True)
if __name__=='__main__':main()
