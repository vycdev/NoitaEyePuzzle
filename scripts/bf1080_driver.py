"""Serial stage driver;all inputs/outputs/grades use distinct pushed seals."""
from bf1080_common import *
def run(script,*args):
 clock('driver_stage_before',script=script,args=args)
 subprocess.run([PY,str(ROOT/'scripts'/script),*args],check=True)
def cohort(phase,profile):
 for action in ['generate','run','grade']:run('bf1080_campaign.py',action,phase,profile)
 return read(R/f'{phase.upper()}1080_{profile}.json')['summary']['passed']
def gate_and_eye(profile):
 if cohort('gate',profile):
  for action in ['nulls','parent','readout']:run('bf1080_eye.py',action,profile)
def main():
 clock('serial_driver_before');assert(R/'IMPLEMENTATION1080.json').exists()
 for action in ['preservation','known_controls','replay']:run('bf1080_controls.py',action)
 run('bf1080_campaign.py','freeze');passing=[]
 if read(R/'SAVED_CONTROLS1080.json')['status']=='PASS':
  for m in MODELS[:3]:
   profile='EN_'+m
   if cohort('pilot',profile):passing.append(profile)
 for profile in passing:gate_and_eye(profile)
 clock('stage4_fallback_before')
 run('bf1080_fallback.py','finnish')
 for action in ['run','grade']:run('bf1080_campaign.py',action,'pilot','FI_ROTATE7')
 if read(R/'PILOT1080_FI_ROTATE7.json')['summary']['passed']:
  run('bf1080_fallback.py','finnish_sources');gate_and_eye('FI_ROTATE7')
 run('bf1080_fallback.py','orders')
 if cohort('pilot','ORDER_WEAVE3'):gate_and_eye('ORDER_WEAVE3')
 run('bf1080_replay.py');run('bf1080_recount.py');clock('serial_science_complete');checkpoint('all science, seed replay and independent call recount before lane1 closeout')
if __name__=='__main__':main()
