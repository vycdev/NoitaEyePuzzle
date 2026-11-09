"""Read-only confirmation in the owner runner's current.json and state."""
from cj1220_common import *

def main():
 clock('stage2_acceptance_readonly_check')
 current=Path('/Users/vycdev/eyeloop/longjob/current.json');statepath=current.parent/'state'
 try:c=read(current)
 except FileNotFoundError:
  print(json.dumps(dict(accepted=False,state='RUNNER_TRANSITION')),flush=True);return
 state=statepath.read_text().strip()if statepath.exists()else'RUNNER_TRANSITION'
 if c.get('name')!='cribmenu_job_1220':
  print(json.dumps(dict(accepted=False,current_name=c.get('name'),state=state)),flush=True);return
 assert c['step']==1220 and c['workers']==1 and c['max_hours']==44
 assert c['command']==[PY,'-B','scripts/cj1220_job.py','--resume']
 x=read(R/'JOB_STATUS1220.json');f=read(R/'FREEZE_JOB1220.json')
 if x.get('accepted')and x.get('runner_state')==state:
  print(json.dumps(dict(accepted=True,state=state,unchanged=True)),flush=True);return
 accepted=dt.datetime.fromtimestamp(c['accepted'],dt.timezone.utc)
 x.update(status='ACCEPTED_'+state.upper(),accepted=True,accepted_utc=accepted.isoformat(),runner_state=state,runner_current=c,confirmed_readonly_utc=dt.datetime.now(dt.timezone.utc).isoformat(),expected_finish_utc=(accepted+dt.timedelta(seconds=f['charged_seconds'])).isoformat(),runner_deadline_utc=dt.datetime.fromtimestamp(c['deadline'],dt.timezone.utc).isoformat(),runner_files_read_only=True,job_copy_opened=False)
 write(R/'JOB_STATUS1220.json',x)
 clock('stage2_complete_accepted',runner_state=state)
 checkpoint('stage2 runner acceptance confirmed from current.json and state only')

if __name__=='__main__':main()
