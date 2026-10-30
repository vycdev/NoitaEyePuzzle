"""Re-run frozen scientific code under a new three-hour replay clock."""
import runpy,sys,time
from pathlib import Path
import study
start=time.monotonic()
def replay_clock(stage):
 elapsed=time.monotonic()-start
 print(stage,'replay elapsed seconds',round(elapsed,3),flush=True)
 if elapsed>=10800:raise TimeoutError('replay cap')
 return elapsed
study.clock=replay_clock
runpy.run_path(str(Path(__file__).with_name('rebuild.py')),run_name='__main__')
