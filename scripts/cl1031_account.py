import sys;sys.dont_write_bytecode=True
from cl1031_common import *
# Conservative two-worker envelope includes all orchestration and idle time.
# Stop scientific work at110wall minutes, retaining20machine minutes closeout.
def account(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();x=dict(stage=stage,start_utc=START.isoformat(),utc=now.isoformat(),awake_minutes=elapsed/60,conservatively_charged_machine_minutes=elapsed/30,hard_awake_minutes=240,machine_budget_minutes=240,reserved_closeout_machine_minutes=20,workers_max=2,thread_limits={k:os.environ[k]for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS']},rule='twice all elapsed wall time; includes two-worker overlap, metadata, reasoning, waits, git, verification and closeout; no Mac sleep or power/event logs')
 write(R/'ACCOUNTING1031.json',x);print(json.dumps(x),flush=True);return x
if __name__=='__main__':account(sys.argv[1])
