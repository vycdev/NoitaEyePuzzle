"""Prove durable resume retained completed calls; prepare validated scheduler payload."""
from tf1172_common import *
import tf1172_tail_future as future

def main():
 old=read(G/'tail/BEFORE_RESUME.json');calls=list((G/'tail/production').glob('*/*/calls/*.json'));starts=list((G/'tail/production').glob('*/*/attempts/*.start.json'))
 assert old['calls']
 for rel,h in old['calls'].items():assert sha(G/rel)==h
 finished_stems={str(Path(rel).parent.parent/'attempts'/Path(rel).stem) for rel in old['calls']}
 new_starts=[p for p in starts if str(p.relative_to(G))not in old['starts']]
 for p in new_starts:
  stem=str(p.relative_to(G)).rsplit('_',1)[0]
  assert stem not in finished_stems,(stem,'REPEATED_FINISHED_CALL')
 progs=[read(p)for p in (G/'tail/production').glob('*/*/RESULT.json')]
 assert all(not z['active']and z['failed_control']is None for z in progs)
 write(R/'LONGJOB_PRECHECK1172.json',dict(status='PASS',exact_command=read(R/'LONGJOB_ACCEPT_VALIDATION1172.json')['command'],durations_seconds=[70,40],workers=1,finished_before_resume=len(old['calls']),finished_after_resume=len(calls),finished_calls_unchanged=True,new_attempts_for_finished_calls=0,new_attempts=len(new_starts),resource=read(G/'tail/RESOURCES.json'),results=[dict(status=z['status'],done=z['done'],remaining=z['remaining'],caps=z['caps'],seconds=z['this_controller_wall_seconds'])for z in progs],all_active_reaped=True))
 # Keep per-shard durable outputs exactly as the test left them. Production
 # resumes those checkpoints; the pre-1169 completed index stays immutable.
 effective=future.load_request(R/'REQUEST_DRAFT_1172_LONGJOB_READY.json')
 payload={k:effective[k]for k in ['name','command','step','max_hours','workers','purpose']}
 assert re.fullmatch(r'[a-z0-9_]{3,60}',payload['name'])
 assert isinstance(payload['command'],list)and payload['command']and all(isinstance(c,str)for c in payload['command'])
 assert 0<float(payload['max_hours'])<=48 and 1<=int(payload['workers'])<=2
 write(R/'SCHEDULER_PAYLOAD1172.json',payload)
 clock('stage0_longjob_precheck_complete',completed=len(calls))
if __name__=='__main__':main()
