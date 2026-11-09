"""Publish the already tested request; runner-state confirmation is read only."""
from cj1220_common import *

def main():
 guard('stage2_before_request')
 f=read(R/'FREEZE_JOB1220.json');p=read(R/'FREEZE_PUSH1220.json')
 assert p['freeze']==pin(R/'FREEZE_JOB1220.json')
 assert read(R/'RESUME_TEST1220.json')['status']=='PASS'
 assert read(R/'JOB_CHECKS1220.json')['status']=='PASS'
 checkpoint('stage2 request preflight and tested program ready')
 subprocess.run(['git','diff','--quiet'],check=True)
 free=shutil.disk_usage(ROOT).free
 request=dict(name='cribmenu_job_1220',step=1220,command=[PY,'-B','scripts/cj1220_job.py','--resume'],max_hours=44,workers=1,purpose='Frozen powered M1-6C12 BANK1193 prefix with equal paired decoys and8structuralparents on first64entries; exact physical reencryption+A27v3 for candidates, complete-prefix MENU_EXCESS only, caps UNKNOWN.')
 if free<12*1024**3:
  write(R/'REQUEST_DRAFT_1220.json',dict(status='REQUEST_DRAFT_1220',tested=True,unsubmitted=True,free_bytes=free,required_bytes=12*1024**3,request=request))
  write(R/'JOB_STATUS1220.json',dict(status='REQUEST_DRAFT_1220_DISK_BELOW_12_GIB',submitted=False,accepted=False,free_bytes=free,expected_finish=None))
  checkpoint('stage2 tested request remains unsubmitted below12GiB')
  return
 path=ROOT/'results/longjob/generated/REQUEST.json';path.parent.mkdir(parents=True,exist_ok=True)
 assert not path.exists(),'Existing request must not be overwritten'
 # The freeze and tested worker have already been pushed. No numerical
 # work is launched from this clone after this point.
 from cj1220_job import atomic
 atomic(path,request)
 now=dt.datetime.now(dt.timezone.utc)
 write(R/'JOB_STATUS1220.json',dict(status='REQUESTED_AWAITING_ACCEPTANCE',submitted=True,accepted=False,request_utc=now.isoformat(),free_bytes_at_request=free,request=pin(path),request_body=request,expected_finish_if_accepted_now=(now+dt.timedelta(seconds=f['charged_seconds'])).isoformat(),maximum_hours=44,freeze=pin(R/'FREEZE_JOB1220.json')))
 clock('stage2_request_written',free_bytes_at_request=free,workers_after_request=1)
 checkpoint('stage2 tested frozen cribmenu_job_1220 request written')

if __name__=='__main__':main()
