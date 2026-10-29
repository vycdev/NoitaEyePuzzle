"""Regenerate complete analyzed packet/score streams under a fresh ignored path."""
from common import *
import subprocess
def main():
 destination=Path(sys.argv[1]).resolve();assert destination.is_relative_to(GEN.resolve()) and not destination.exists()
 destination.mkdir();sys.path.insert(0,str(OUT));import run
 run.verify_seal();original_out=OUT;original_gen=GEN
 # Keep dependencies and code rooted at the original repository. Only the
 # output globals change; the original worker takes an explicit destination.
 import common
 common.OUT=destination;common.GEN=destination
 run.OUT=destination;run.GEN=destination
 receipts=[]
 for stage in ['grid_pilot_v2','grid']:
  jobs=original_gen/(stage+'_jobs.json');dst=destination/(stage+'_packets.jsonl')
  with (destination/(stage+'.log')).open('x') as log:
   subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(original_out/'worker.cjs'),str(jobs),str(dst),str(time.time()+600)],cwd=ROOT,env=env(),stdout=log,stderr=log,check=True,timeout=600)
  assert sha(dst.read_bytes())==sha((original_gen/(stage+'_packets.jsonl')).read_bytes())
  ss=run.score(stage,rows(dst));expected=rows(original_gen/(stage+'_scores.jsonl'));assert ss==expected
  receipts.append(dict(stage=stage,packets=len(ss),ciphertext_packet_bytes_identical=True,all_scores_identical=True))
 save('REGENERATION.json',dict(status='PASS',receipts=receipts))
if __name__=='__main__':main()
