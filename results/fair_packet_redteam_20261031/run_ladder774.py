print('774_RUN_LADDER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,runpy,json
from pathlib import Path
D=Path(__file__).resolve().parent
status=json.loads((D/'PILOT_STATUS.json').read_text())
if any(status['instruments'].values()):runpy.run_path(str(D/'ladder774.py'),run_name='__main__')
else:
 sys.path.insert(0,str(D));from common774 import *
 save('STAGE3_STATUS.json',dict(stopped=True,blocker='Both instruments failed the frozen pilots',checkpoint=clock('stage3_stop')))
