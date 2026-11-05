"""Conservative two-worker accounting from own elapsed time and call receipts."""
from sa1055_common import *
def budget(stage):
 now=datetime.datetime.now(datetime.timezone.utc);awake=(now-START).total_seconds();parallel=[]
 for name in ['SANITY','R0','R48','GATE','EYE']:
  p=R/f'{name}_OUTPUT_SEAL1055.json'
  if p.exists():
   x=read(p);parallel.extend(x.get('outputs',[]))
 # At most two workers: overlap <= half the sum of their wall durations.
 overlap_upper=sum(r['wall_seconds']for r in parallel)/2
 ledger=R/'MACHINE1055.jsonl';ledger_sum=sum(json.loads(s)['seconds']for s in ledger.read_text().splitlines())
 total=max(awake+overlap_upper,ledger_sum);row=dict(stage=stage,utc=now.isoformat(),awake_seconds=awake,second_worker_overlap_upper_seconds=overlap_upper,ledger_seconds=ledger_sum,conservative_machine_seconds=total,reserved_closeout_seconds=1200,numerical_remaining_seconds=max(0,10800-total),rule='Every awake second plus upper bound on own second-worker overlap; includes all administration, network, compilation, source preparation, serial controls, waits, recount and Git. Maximum with independently overcharged stage ledger.',workers_at_most=2,library_threads_per_worker=1)
 write(R/'BUDGET1055.json',row);print(json.dumps(row),flush=True);assert total<12000 and awake<12600
 return row
if __name__=='__main__':budget(sys.argv[1])
