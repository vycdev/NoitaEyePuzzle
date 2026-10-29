"""Replay frozen seeds in a fresh task-local directory, preserving original receipts.

This is a reproduction only; it cannot supply fresh inference or recovery credit.
"""
import os,sys,json,time,datetime as dt,subprocess
from pathlib import Path
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
import audit
ORIGINAL=Path(__file__).resolve().parent

def main():
 if len(sys.argv)!=2:raise SystemExit('usage: python reproduce.py NEW_NAME (under this task generated/)')
 name=sys.argv[1]
 if not name.replace('_','').replace('-','').isalnum():raise SystemExit('Use a simple new directory name')
 destination=ORIGINAL/'generated'/name
 destination.mkdir(parents=True,exist_ok=False)
 gen=destination/'generated';gen.mkdir();(gen/'tmp').mkdir();(gen/'cache').mkdir()
 for n in ['PROTOCOL.json','PROTOCOL.sha256','KEY_BITS.json','IDEAS_CATALOG.json']:(destination/n).write_bytes(audit.read(ORIGINAL/n))
 # Node resolves the script symlink to its original path, retaining ROOT.
 for n in ['worker.cjs','run.py','audit.py']:(destination/n).symlink_to(ORIGINAL/n)
 audit.OUT=destination;audit.GEN=gen
 started=time.monotonic()
 def replay_clock(stage):
  elapsed=time.monotonic()-started;assert elapsed<12600,'reproduction cap'
  q=dict(stage=stage,utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_seconds=elapsed,reproduction_only=True)
  with(destination/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(q)+'\n')
  print(json.dumps(q),flush=True);return elapsed
 audit.clock=replay_clock
 # These modules inherit the redirected output directory and reproduction clock.
 import run
 env=dict(os.environ,NOITA_DATA_ROOT=str(audit.ROOT),TMPDIR=str(gen/'tmp'),XDG_CACHE_HOME=str(gen/'cache'),PYTHONDONTWRITEBYTECODE='1')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(ORIGINAL/'worker.cjs'),'preflight','/dev/null',str(gen/'preflight.json'),'0'],env=env,check=True)
 for task in ['saved','pilot','commitment','validate','screen','confirm','nulls']:getattr(run,task)()
 import verify
 verify.main()
 wanted=json.loads(audit.read(ORIGINAL/'SCREEN.json'));actual=json.loads(audit.read(destination/'SCREEN.json'))
 assert wanted==actual,'screen differs from frozen receipt'
 assert json.loads(audit.read(ORIGINAL/'CONFIRM.json'))==json.loads(audit.read(destination/'CONFIRM.json'))
 (destination/'REPLAY_CHECK.json').write_text(json.dumps(dict(pass_screen_exact=True,pass_confirm_exact=True,original_receipts_preserved=True,not_fresh_cases=True),indent=2)+'\n')
 print('PASS: exact screen and confirmation-decision replay',flush=True)
if __name__=='__main__':main()
