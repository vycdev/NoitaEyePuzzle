from common881 import *
from controls881 import controlsA
from studyA881 import run
from power881 import powerA
from validate881 import validate,reset_replay

def chain():
 controlsA();run('pilot',128);powerA();validate('pilot','A');reset_replay()
 if not read(D/'A_POWER.json')['pass']:
  write(D/'A_STATUS.json',dict(label='UNPOWERED',reason='Required wrong-side mutant or25-minute main forecast failed'));checkpoint('A_stopped_UNPOWERED');return
 write(D/'A_MAIN_CODE_PINS.json',{p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp']})
 run('main',1024);validate('main','A');checkpoint('A_research_complete')
if __name__=='__main__':chain()
