"""Serial continuation after stronger engine qualification; stop on readable text."""
from pd1086_common import *
def child(script,*args):subprocess.run([PY,str(ROOT/'scripts'/script),*args],check=True)
def main():
 child('pd1086_reach_controls.py');child('pd1086_reach_power.py');ready=read(R/'POWER_REACH1086.json')['kept']
 if not ready:
  write(R/'RECOVERY_STATUS1086.json',dict(status='NOT_ADMITTED',pilot_calls=0,gate_calls=0,eye_calls=0,reason='No recipe completed the synthetic exact-power prerequisite; caps remain UNKNOWN for identifiability and Eye exclusion.'));clock('stage3_complete_no_qualifier');checkpoint('record recovery and Eye gate not admitted');return
 child('pd1086_campaign.py','freeze')
 for name in ready:
  if clock('recipe_recovery_budget_check',recipe=name)+8*120+1200>12600:
   write(R/f'{name}_TIME_LIMIT1086.json',dict(stage='pilot',blocker='210minute task limit cannot fit the frozen8callcohort plus20minutecloseoutreserve',calls=0));continue
  for phase in ['pilot','gate']:
   if phase=='gate'and not read(R/f'{name}_pilot_GRADE1086.json')['passed']:break
   if phase=='gate'and clock('gate_budget_check',recipe=name)+13*120+1200>12600:
    write(R/f'{name}_TIME_LIMIT1086.json',dict(stage='gate',blocker='210minute task limit cannot fit the frozen gate, five Eye calls and20minute closeout reserve',calls=0));break
   for action in ['prepare','run','grade']:child('pd1086_campaign.py',action,name,phase)
  gp=R/f'{name}_gate_GRADE1086.json'
  if gp.exists()and read(gp)['passed']:
   child('pd1086_eye.py','eye',name)
   if(R/f'{name}_EYE_CLASS_SEAL1086.json').exists():child('pd1086_eye.py','readout',name)
 clock('stage3_complete');checkpoint('record all admitted recovery cohorts')
if __name__=='__main__':main()
