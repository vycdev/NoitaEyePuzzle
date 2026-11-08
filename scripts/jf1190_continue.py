"""Sequential foreground stage continuation; scientific children remain monitored."""
from jf1190_common import *
def main():
 for script in('cached','pair_replay','alternative','stage3','stage4','third'):
  clock('continuation_before',script=script)
  with(G/f'logs/{script}.log').open('w')as f:subprocess.run([PY,f'scripts/jf1190_{script}.py'],stdout=f,stderr=subprocess.STDOUT,check=True)
  if(R/'ALERT1190.json').exists():
   print('ALERT1190: stopped further fits; independent replay/verification required',flush=True)
   subprocess.run([PY,'scripts/jf1190_harness.py','300','final_replay','scripts/jf1190_replay.py'],check=True)
   subprocess.run([PY,'scripts/jf1190_finish.py'],check=True);return
 clock('continuation_before',script='replay');subprocess.run([PY,'scripts/jf1190_harness.py','300','final_replay','scripts/jf1190_replay.py'],check=True)
 subprocess.run([PY,'scripts/jf1190_finish.py'],check=True)
if __name__=='__main__':main()
