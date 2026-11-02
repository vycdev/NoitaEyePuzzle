from common881 import *
from controls881 import controlsB
from studyB881 import run
from power881 import powerB
from validate881 import validate

def chain():
 controlsB();run('pilot');powerB();validate('pilot','B')
 if not read(D/'B_POWER.json')['pass']:
  write(D/'B_STATUS.json',dict(label='UNPOWERED',reason='Whole-rule measured-rate power below.80 or30-minute main forecast failed'));checkpoint('B_stopped_UNPOWERED');return
 write(D/'B_MAIN_CODE_PINS.json',{p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp']})
 if (D/'A_MAIN.json').exists():assert read(D/'A_MAIN.json')['seconds']<1800
 run('main');validate('main','B');checkpoint('B_research_complete')
if __name__=='__main__':chain()
