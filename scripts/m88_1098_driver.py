"""One numerical child at a time; stage checkpoints are pushed by each action."""
from m88_1098_common import *
def run(script,*args):subprocess.run([PY,'-B',str(ROOT/'scripts'/script),*args],cwd=ROOT,check=True)
def pilots():
 for row in read(R/'CONTROLS1098.json')['rows']:
  if row['status']=='PASS':run('m88_1098_campaign.py','pilot',row['family'])
 run('m88_1098_campaign.py','freezes')
def gates():
 for name in read(R/'GATE_SELECTION1098.json')['eligible']:
  for action in ['prepare','run','grade']:run('m88_1098_campaign.py',action,name)
 run('m88_1098_campaign.py','stage2_summary')
def eyes():
 for name in read(R/'GATES1098.json')['gated']:
  run('m88_1098_eye.py','eye',name)
  if (R/f'{name}_EYE_CLASS_SEAL1098.json').exists():run('m88_1098_eye.py','readout',name)
 run('m88_1098_eye.py','summary')
if __name__=='__main__':globals()[sys.argv[1]]()
