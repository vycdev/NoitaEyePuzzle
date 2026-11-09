"""Prepare an unsubmitted cap-continuation draft; never touch a job queue."""
from cs1213_common import *
def main():
 clock('request_draft');capped=[]
 for p in sorted(R.glob('SEAL_*.json')):
  s=read(p);o=read(ROOT/s['output']['path'])if s.get('output')else dict(status='NO_OUTPUT')
  if o['status']in('CAPPED','NO_OUTPUT','CHILD_ERROR'):capped.append(dict(tag=p.stem,status=o['status'],cap=s['cap'],seal=pin(p)))
 dump('REQUEST_DRAFT_1213',dict(utc=utc(),status='DRAFT_UNSUBMITTED',submitted=False,new_job=False,capped_calls=capped,purpose='Continue only capped synthetic prerequisite or admitted exact-legality packets under unchanged frozen mechanics, with fresh gate required before anynewEyeRrun. Completed actual-input calls are not rerun.',prerequisites=['Verify all pins and repeat only synthetic finite/physical controls.','Honor existing sealed output exposure, reservations and the owner98%pluscertifiedequivalence rule.','Atmost2singlethreadnumericalworkers; disk>=5GiBbeforelaunch, stopownedchildrenbelow3GiB; checklongjobstatusbeforeeachwave.'],stage1_request='Complete the remaining AF survivor counts and exact first-death cells for every disclosed necessary relaxation. Stage1caps/count intervals are not full-menu exclusions.',scope='Unsubmitted draft only. No changes to long-job paths, settings or other processes.'))
if __name__=='__main__':main()
