"""Charge slot snapshot/launcher time in addition to the collected solver time."""
from a30q954_common import *
import argparse,re
def account(rule):
 b=Path('/Users/vycdev/eyeloop/longjob');assert(b/'state').read_text().strip()=='finished';cur=read(b/'current.json');assert cur['command'][cur['command'].index('--rule')+1]==rule
 log=(b/'job.log').read_text();start=re.search(r'^--- start (\S+)',log,re.M)[1];end=re.search(r'^--- end (\S+) rc=0',log,re.M)[1]
 stamp=lambda x:datetime.datetime.fromisoformat(x.replace('Z','+00:00')).timestamp()
 snapshot=max(0,stamp(start)-cur['accepted']);wall=stamp(end)-stamp(start);reported=read(R/f'GATE_{rule}.json')['wall_seconds'];extra=max(0,wall-reported)
 p=R/f'SLOT_DELIVERY_{rule}.json';old=read(p)if p.exists()else{}
 if not old.get('charged_single_worker'):charge(rule+'_slot_snapshot_and_launch',snapshot)
 if not old.get('launcher_allowance_charged'):charge(rule+'_slot_launcher_extra',extra,2)
 write(p,dict(accepted_epoch=cur['accepted'],worker_start_utc=start,worker_end_utc=end,snapshot_and_launch_seconds=snapshot,slot_wall_seconds=wall,collector_reported_seconds=reported,additional_launcher_seconds=extra,charged_single_worker=True,launcher_allowance_charged=True))
 print(json.dumps(read(p)),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--rule',required=True);a=p.parse_args();account(a.rule)
