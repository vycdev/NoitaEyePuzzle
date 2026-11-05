from ct1085_common import *
def run(*args):
 clock('driver_before',args=list(args))
 p=subprocess.run([PY,'-B',str(ROOT/'scripts'/args[0]),*args[1:]],cwd=ROOT)
 if p.returncode==86:raise SystemExit(86)
 assert p.returncode==0,args

def main():
 run('ct1085_campaign.py','freeze')
 for m in read(R/'PROPOSALS_JUMP1085.json')['kept']:
  for phase in ['pilot','gate']:
   if phase=='gate'and not read(R/f'{m}_pilot_GRADE1085.json')['passed']:break
   for action in ['prepare','run','grade']:run('ct1085_campaign.py',action,m,phase)
  p=R/f'{m}_gate_GRADE1085.json'
  if p.exists()and read(p)['passed']:
   run('ct1085_eye.py','eye',m)
   if(R/f'{m}_EYE_CLASS_SEAL1085.json').exists():run('ct1085_eye.py','readout',m)
 clock('stage3_complete')
if __name__=='__main__':main()
