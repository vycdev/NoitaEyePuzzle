"""Bounded closeout replay of frozen proofs or deterministic synthetic inputs."""
from s3c1230_common import *
import signal
MODE=sys.argv[1]
def timeout(sig,frame):raise TimeoutError('CLOSEOUT_VERIFICATION_BUDGET')
def main():
 f=read(R/'CLOSEOUT_VERIFICATION_FREEZE1230.json');pushed('CLOSEOUT_VERIFICATION_FREEZE1230');assert MODE in ['bounds','seeds'];signal.signal(signal.SIGALRM,timeout);signal.alarm(f['budgets_seconds'][MODE])
 try:
  if MODE=='bounds':
   assert pin(ROOT/'scripts/s3c1230_verify_bounds.py')==f['bounds_code'];from s3c1230_verify_bounds import verify
  else:
   assert pin(ROOT/'scripts/s3c1230_replay_inputs.py')==f['synthetic_code'];from s3c1230_replay_inputs import verify
  verify()
 except TimeoutError as e:dump('VERIFICATION_TIME_GUARD1230_'+MODE,dict(utc=utc(),status='PARTIAL_VERIFICATION_TIME_LIMIT',reason=str(e),no_new_model_query=True))
 finally:signal.alarm(0)
if __name__=='__main__':main()
