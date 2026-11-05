"""Conservative accounting adds preparation overlap to the frozen search ledger."""
from sa1060_common import *
def budget(stage):
 now=datetime.datetime.now(datetime.timezone.utc);awake=(now-START).total_seconds()
 checkpoints=[json.loads(s)for s in (R/'CLOCK1060.jsonl').read_text().splitlines()]
 # Charge the entire initial preparation interval a second time: it contains
 # overlapping own source preparation, compile and control replay, including
 # the failed pre-model call. This upper bound requires no process audit.
 prep=max((r['awake_seconds']for r in checkpoints if r['stage']=='stage0_complete'),default=0)
 parallel=sum(sum(r['wall_seconds']for r in read(p).get('outputs',[]))/2 for p in R.glob('*_OUTPUT_SEAL1060.json'))
 total=awake+prep+parallel
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=awake,preparation_second_worker_overlap_upper_seconds=prep,parallel_search_second_worker_overlap_upper_seconds=parallel,conservative_machine_seconds=total,reserved_closeout_seconds=1200,workers_at_most=2,numerical_threads_per_worker=1,rule='Every elapsed second plus whole initial preparation interval as an upper bound on initial second-worker overlap, plus half all parallel search-call durations. Includes administrative, source/network, compile, controls, failed setup, waits, recount and Git.')
 write(R/'BUDGET1060.json',row);assert awake<12600 and total<12000
 return row
if __name__=='__main__':print(json.dumps(budget(sys.argv[1])))
