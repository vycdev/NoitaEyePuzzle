"""Sequential remaining stages; one numerical child at a time."""
from cx1142_common import *
def run(script,*args):
 clock('controller_before',script=script,args=args)
 subprocess.run([sys.executable,'-B',str(ROOT/'scripts'/script),*args],cwd=ROOT,check=True)
def main():
 assert read(R/'COUNTCRIB1142.json')['status']=='PASS';pushed(R/'COUNTCRIB1142.json')
 # Additive native batch mode is qualified before the frozen pilot binary.
 run('cx1142_batch.py','qualify');checkpoint('stage1 additive batch wrapper qualified on every rule group')
 for action in ['freeze','generate','solve','grade']:run('cx1142_pilot.py',action,'power')
 clock('stage3_before')
 if read(R/'POWER1142.json')['passed']:
  for action in ['freeze','generate','solve','grade']:run('cx1142_pilot.py',action,'gate')
 else:
  write(R/'STAGE3_DISPOSITION1142.json',dict(status='NOT_RUN_CONDITION_FALSE',reason='Four-plant software pilot is not POWERED under the frozen success rule.',gate_seeds=list(range(1142400000,1142400004)),gate_nulls=list(range(1142450000,1142450004)),generated=False,owner_gate_credit=0));checkpoint('stage3 owner-gate conditional disposition after measured pilot wall')
 run('cx1142_batch.py','price');run('cx1142_eye.py','freeze');run('cx1142_eye.py','run');run('cx1142_close.py','finish');clock('controller_finished')
if __name__=='__main__':main()
